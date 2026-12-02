"""Status do pedido, devolução de estoque e cancelamento solicitado (RF10, spec 005)."""

from concurrent.futures import ThreadPoolExecutor

import pytest

from app.models import Pedido, Produto


@pytest.fixture
def produto(criar_categoria, criar_produto):
    return criar_produto(criar_categoria(), "Camiseta Corvo", preco="79.90", estoque=10)


@pytest.fixture
def dono(criar_usuario):
    return criar_usuario("cliente", "dono@exemplo.com")


def _estoque(sessao, produto):
    sessao.expire_all()
    return sessao.get(Produto, produto.id).estoque


def _pedido(sessao, pedido):
    sessao.expire_all()
    return sessao.get(Pedido, pedido.id)


def _mudar(cliente, cabecalho, pedido, status):
    return cliente.patch(f"/pedidos/{pedido.id}/status", json={"status": status}, headers=cabecalho)


# --- Transições --------------------------------------------------------------


@pytest.mark.parametrize(
    "de,para",
    [
        ("aguardando_pagamento", "pago"),
        ("aguardando_pagamento", "cancelado"),
        ("pago", "enviado"),
        ("pago", "cancelado"),
        ("enviado", "entregue"),
        ("enviado", "cancelado"),
    ],
)
def test_transicao_permitida(cliente, cabecalho_admin, criar_pedido, produto, dono, de, para):
    pedido = criar_pedido(dono, [(produto, 1)], status=de)

    r = _mudar(cliente, cabecalho_admin, pedido, para)

    assert r.status_code == 200
    assert r.json()["status"] == para
    assert r.json()["cliente"]["email"] == "dono@exemplo.com"


@pytest.mark.parametrize(
    "de,para",
    [
        ("aguardando_pagamento", "enviado"),
        ("aguardando_pagamento", "entregue"),
        ("aguardando_pagamento", "aguardando_pagamento"),
        ("pago", "entregue"),
        ("pago", "aguardando_pagamento"),
        ("enviado", "pago"),
        ("entregue", "pago"),
        ("entregue", "cancelado"),
        ("cancelado", "pago"),
        ("cancelado", "cancelado"),
    ],
)
def test_transicao_proibida_da_409_e_nao_muda_nada(
    cliente, cabecalho_admin, criar_pedido, sessao, produto, dono, de, para
):
    pedido = criar_pedido(dono, [(produto, 1)], status=de)

    r = _mudar(cliente, cabecalho_admin, pedido, para)

    assert r.status_code == 409
    corpo = r.json()
    assert corpo["type"].endswith("/erros/transicao-invalida")
    assert corpo["status_atual"] == de
    assert _pedido(sessao, pedido).status == de
    assert _estoque(sessao, produto) == 10


def test_status_desconhecido_e_campo_extra_dao_422(cliente, cabecalho_admin, criar_pedido, produto, dono):
    pedido = criar_pedido(dono, [(produto, 1)])

    assert _mudar(cliente, cabecalho_admin, pedido, "voando").status_code == 422
    r = cliente.patch(f"/pedidos/{pedido.id}/status", json={"status": "pago", "valor_total": "1"},
                      headers=cabecalho_admin)
    assert r.status_code == 422


def test_mudar_status_exige_admin(cliente, cabecalho_cliente, criar_pedido, produto, dono):
    pedido = criar_pedido(dono, [(produto, 1)])

    assert _mudar(cliente, cabecalho_cliente, pedido, "pago").status_code == 403
    assert cliente.patch(f"/pedidos/{pedido.id}/status", json={"status": "pago"}).status_code == 401


def test_mudar_status_de_pedido_inexistente_da_404(cliente, cabecalho_admin):
    r = cliente.patch("/pedidos/9999/status", json={"status": "pago"}, headers=cabecalho_admin)

    assert r.status_code == 404


# --- Cancelamento devolve estoque --------------------------------------------


@pytest.mark.parametrize("de", ["aguardando_pagamento", "pago", "enviado"])
def test_cancelar_devolve_o_estoque(cliente, cabecalho_admin, criar_pedido, sessao, produto, dono, de):
    pedido = criar_pedido(dono, [(produto, 3)], status=de)

    r = _mudar(cliente, cabecalho_admin, pedido, "cancelado")

    assert r.status_code == 200
    assert _estoque(sessao, produto) == 13


def test_cancelar_duas_vezes_nao_devolve_de_novo(cliente, cabecalho_admin, criar_pedido, sessao, produto, dono):
    pedido = criar_pedido(dono, [(produto, 3)])

    assert _mudar(cliente, cabecalho_admin, pedido, "cancelado").status_code == 200
    assert _mudar(cliente, cabecalho_admin, pedido, "cancelado").status_code == 409
    assert _estoque(sessao, produto) == 13


def test_cancelar_devolve_tambem_a_produto_desativado_e_a_varios_itens(
    cliente, cabecalho_admin, criar_pedido, criar_categoria, criar_produto, sessao, dono
):
    categoria = criar_categoria()
    a = criar_produto(categoria, "A", estoque=1)
    b = criar_produto(categoria, "B", ativo=False, estoque=0)
    pedido = criar_pedido(dono, [(a, 2), (b, 4)], status="pago")

    assert _mudar(cliente, cabecalho_admin, pedido, "cancelado").status_code == 200
    assert _estoque(sessao, a) == 3
    assert _estoque(sessao, b) == 4


def test_dois_cancelamentos_simultaneos_devolvem_uma_vez_so(
    cliente, cabecalho_admin, criar_pedido, sessao, produto, dono
):
    pedido = criar_pedido(dono, [(produto, 3)], status="pago")

    with ThreadPoolExecutor(max_workers=2) as pool:
        codigos = sorted(pool.map(lambda _: _mudar(cliente, cabecalho_admin, pedido, "cancelado").status_code, range(2)))

    assert codigos == [200, 409]
    assert _estoque(sessao, produto) == 13


# --- Solicitação de cancelamento ---------------------------------------------


@pytest.mark.parametrize("de", ["aguardando_pagamento", "pago", "enviado"])
def test_cliente_solicita_cancelamento_sem_mudar_status_nem_estoque(
    cliente, cabecalho_de, criar_pedido, sessao, produto, dono, de
):
    pedido = criar_pedido(dono, [(produto, 2)], status=de)

    r = cliente.post(f"/pedidos/{pedido.id}/cancelamento", headers=cabecalho_de(dono))

    assert r.status_code == 200
    assert r.json()["cancelamento_solicitado"] is True
    assert r.json()["pode_solicitar_cancelamento"] is False
    assert r.json()["status"] == de
    assert _estoque(sessao, produto) == 10


def test_solicitar_de_novo_da_409(cliente, cabecalho_de, criar_pedido, produto, dono):
    pedido = criar_pedido(dono, [(produto, 1)])
    url = f"/pedidos/{pedido.id}/cancelamento"

    assert cliente.post(url, headers=cabecalho_de(dono)).status_code == 200
    assert cliente.post(url, headers=cabecalho_de(dono)).status_code == 409


@pytest.mark.parametrize("de", ["entregue", "cancelado"])
def test_nao_solicita_em_pedido_finalizado(cliente, cabecalho_de, criar_pedido, produto, dono, de):
    pedido = criar_pedido(dono, [(produto, 1)], status=de)

    r = cliente.post(f"/pedidos/{pedido.id}/cancelamento", headers=cabecalho_de(dono))

    assert r.status_code == 409


def test_solicitar_pedido_alheio_da_403_e_inexistente_da_404(
    cliente, criar_usuario, cabecalho_de, criar_pedido, sessao, produto, dono
):
    intruso = criar_usuario("cliente", "intruso@exemplo.com")
    pedido = criar_pedido(dono, [(produto, 1)])

    assert cliente.post(f"/pedidos/{pedido.id}/cancelamento", headers=cabecalho_de(intruso)).status_code == 403
    assert cliente.post("/pedidos/9999/cancelamento", headers=cabecalho_de(intruso)).status_code == 404
    assert _pedido(sessao, pedido).cancelamento_solicitado_em is None


def test_admin_e_visitante_nao_solicitam(cliente, cabecalho_admin, criar_pedido, produto, dono):
    pedido = criar_pedido(dono, [(produto, 1)])
    url = f"/pedidos/{pedido.id}/cancelamento"

    assert cliente.post(url, headers=cabecalho_admin).status_code == 403
    assert cliente.post(url).status_code == 401


def test_admin_aceita_cancelando_e_a_marca_some(
    cliente, cabecalho_admin, cabecalho_de, criar_pedido, sessao, produto, dono
):
    pedido = criar_pedido(dono, [(produto, 4)], status="pago")
    cliente.post(f"/pedidos/{pedido.id}/cancelamento", headers=cabecalho_de(dono))

    r = _mudar(cliente, cabecalho_admin, pedido, "cancelado")

    assert r.status_code == 200
    assert r.json()["cancelamento_solicitado"] is False
    assert _estoque(sessao, produto) == 14


def test_admin_recusa_e_o_pedido_segue_como_estava(
    cliente, cabecalho_admin, cabecalho_de, criar_pedido, sessao, produto, dono
):
    pedido = criar_pedido(dono, [(produto, 4)], status="pago")
    cliente.post(f"/pedidos/{pedido.id}/cancelamento", headers=cabecalho_de(dono))

    r = cliente.post(f"/pedidos/{pedido.id}/cancelamento/recusar", headers=cabecalho_admin)

    assert r.status_code == 200
    assert r.json()["status"] == "pago"
    assert r.json()["cancelamento_solicitado"] is False
    assert _estoque(sessao, produto) == 10
    # O cliente pode pedir de novo.
    assert cliente.post(f"/pedidos/{pedido.id}/cancelamento", headers=cabecalho_de(dono)).status_code == 200


def test_recusar_sem_pendencia_da_409_e_so_admin_recusa(
    cliente, cabecalho_admin, cabecalho_de, criar_pedido, produto, dono
):
    pedido = criar_pedido(dono, [(produto, 1)])
    url = f"/pedidos/{pedido.id}/cancelamento/recusar"

    assert cliente.post(url, headers=cabecalho_admin).status_code == 409
    assert cliente.post(url, headers=cabecalho_de(dono)).status_code == 403
    assert cliente.post("/pedidos/9999/cancelamento/recusar", headers=cabecalho_admin).status_code == 404
