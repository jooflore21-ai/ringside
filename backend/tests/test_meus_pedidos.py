"""Leitura de pedidos: histórico do cliente, detalhe e lista do administrador (RF09, RF10)."""

import pytest


@pytest.fixture
def produto(criar_categoria, criar_produto):
    return criar_produto(criar_categoria(), "Camiseta Corvo", preco="79.90", estoque=10)


@pytest.fixture
def dono(criar_usuario):
    return criar_usuario("cliente", "dono@exemplo.com")


# --- GET /pedidos/meus -------------------------------------------------------


def test_meus_pedidos_so_os_do_proprio_cliente_do_mais_novo_ao_mais_antigo(
    cliente, criar_usuario, criar_pedido, cabecalho_de, produto, dono
):
    outro = criar_usuario("cliente", "outro@exemplo.com")
    primeiro = criar_pedido(dono, [(produto, 1)])
    criar_pedido(outro, [(produto, 5)])
    segundo = criar_pedido(dono, [(produto, 2)], status="pago")

    r = cliente.get("/pedidos/meus", headers=cabecalho_de(dono))

    assert r.status_code == 200
    corpo = r.json()
    assert corpo["total"] == 2
    assert [p["id"] for p in corpo["itens"]] == [segundo.id, primeiro.id]
    assert corpo["itens"][0]["quantidade_itens"] == 2
    assert corpo["itens"][0]["valor_total"] == "159.80"
    assert corpo["itens"][0]["cliente"] is None
    assert corpo["itens"][0]["cancelamento_solicitado"] is False


def test_meus_pedidos_vazio_da_200(cliente, cabecalho_cliente):
    r = cliente.get("/pedidos/meus", headers=cabecalho_cliente)

    assert r.status_code == 200
    assert r.json() == {"itens": [], "total": 0, "pagina": 1, "tamanho": 10}


def test_meus_pedidos_pagina(cliente, criar_pedido, cabecalho_de, produto, dono):
    for _ in range(3):
        criar_pedido(dono, [(produto, 1)])

    r = cliente.get("/pedidos/meus?tamanho=2&pagina=2", headers=cabecalho_de(dono))

    assert r.json()["total"] == 3
    assert len(r.json()["itens"]) == 1


def test_meus_pedidos_exige_login(cliente):
    assert cliente.get("/pedidos/meus").status_code == 401


def test_tamanho_acima_do_limite_da_422(cliente, cabecalho_cliente):
    assert cliente.get("/pedidos/meus?tamanho=51", headers=cabecalho_cliente).status_code == 422


# --- GET /pedidos/{id} -------------------------------------------------------


def test_dono_ve_o_pedido_completo(cliente, criar_pedido, cabecalho_de, produto, dono):
    pedido = criar_pedido(dono, [(produto, 2)])

    r = cliente.get(f"/pedidos/{pedido.id}", headers=cabecalho_de(dono))

    assert r.status_code == 200
    corpo = r.json()
    assert corpo["status"] == "aguardando_pagamento"
    assert corpo["valor_total"] == "159.80"
    assert corpo["itens"][0]["nome"] == "Camiseta Corvo"
    assert corpo["itens"][0]["preco_unitario"] == "79.90"
    assert corpo["itens"][0]["subtotal"] == "159.80"
    assert corpo["pode_solicitar_cancelamento"] is True
    assert corpo["cliente"] is None and corpo["permitidos"] is None


def test_pedido_de_outro_cliente_da_403(cliente, criar_usuario, criar_pedido, cabecalho_de, produto, dono):
    intruso = criar_usuario("cliente", "intruso@exemplo.com")
    pedido = criar_pedido(dono, [(produto, 1)])

    r = cliente.get(f"/pedidos/{pedido.id}", headers=cabecalho_de(intruso))

    assert r.status_code == 403


def test_pedido_inexistente_da_404(cliente, cabecalho_cliente):
    assert cliente.get("/pedidos/9999", headers=cabecalho_cliente).status_code == 404


def test_detalhe_exige_login(cliente, criar_pedido, produto, dono):
    pedido = criar_pedido(dono, [(produto, 1)])

    assert cliente.get(f"/pedidos/{pedido.id}").status_code == 401


def test_admin_ve_qualquer_pedido_com_cliente_e_permitidos(
    cliente, criar_pedido, cabecalho_admin, produto, dono
):
    pedido = criar_pedido(dono, [(produto, 1)], status="pago")

    r = cliente.get(f"/pedidos/{pedido.id}", headers=cabecalho_admin)

    assert r.status_code == 200
    corpo = r.json()
    assert corpo["cliente"] == {"id": dono.id, "nome": dono.nome, "email": "dono@exemplo.com"}
    assert corpo["permitidos"] == ["enviado", "cancelado"]


def test_id_fora_da_faixa_da_422(cliente, cabecalho_cliente):
    assert cliente.get("/pedidos/99999999999", headers=cabecalho_cliente).status_code == 422


# --- GET /pedidos (administrador) --------------------------------------------


def test_admin_lista_todos_com_cliente(cliente, criar_usuario, criar_pedido, cabecalho_admin, produto, dono):
    outro = criar_usuario("cliente", "outro@exemplo.com")
    criar_pedido(dono, [(produto, 1)])
    criar_pedido(outro, [(produto, 1)])

    r = cliente.get("/pedidos", headers=cabecalho_admin)

    assert r.status_code == 200
    corpo = r.json()
    assert corpo["total"] == 2
    assert {p["cliente"]["email"] for p in corpo["itens"]} == {"dono@exemplo.com", "outro@exemplo.com"}


def test_admin_filtra_por_status(cliente, criar_pedido, cabecalho_admin, produto, dono):
    criar_pedido(dono, [(produto, 1)])
    pago = criar_pedido(dono, [(produto, 1)], status="pago")

    r = cliente.get("/pedidos?status=pago", headers=cabecalho_admin)

    assert [p["id"] for p in r.json()["itens"]] == [pago.id]


def test_status_invalido_da_422(cliente, cabecalho_admin):
    assert cliente.get("/pedidos?status=voando", headers=cabecalho_admin).status_code == 422


def test_admin_filtra_cancelamento_solicitado(cliente, criar_pedido, cabecalho_admin, produto, dono, sessao):
    from datetime import datetime, timezone

    criar_pedido(dono, [(produto, 1)])
    pedido = criar_pedido(dono, [(produto, 1)], cancelamento_solicitado_em=datetime.now(timezone.utc))

    r = cliente.get("/pedidos?cancelamento_solicitado=true", headers=cabecalho_admin)

    assert [p["id"] for p in r.json()["itens"]] == [pedido.id]
    assert r.json()["itens"][0]["cancelamento_solicitado"] is True


def test_lista_do_admin_recusa_cliente_e_visitante(cliente, cabecalho_cliente):
    assert cliente.get("/pedidos", headers=cabecalho_cliente).status_code == 403
    assert cliente.get("/pedidos").status_code == 401
