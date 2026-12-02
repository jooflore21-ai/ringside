"""Fechamento de pedido: serviço, rota e concorrência (RF07/RF08, spec 004)."""

from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.db.sessao import SessaoLocal
from app.models import ItemPedido, Pedido, Produto


def _itens(*pares):
    return {"itens": [{"produto_id": p.id, "quantidade": q} for p, q in pares]}


def _contagens(sessao):
    sessao.expire_all()
    return (
        sessao.scalar(select(func.count()).select_from(Pedido)),
        sessao.scalar(select(func.count()).select_from(ItemPedido)),
    )


def _estoque(sessao, produto):
    sessao.expire_all()
    return sessao.get(Produto, produto.id).estoque


@pytest.fixture
def produto(criar_categoria, criar_produto):
    return criar_produto(criar_categoria(), "Camiseta Corvo", preco="79.90", estoque=5)


# --- Sucesso -----------------------------------------------------------------


def test_cliente_fecha_pedido_com_baixa_de_estoque(cliente, cabecalho_cliente, sessao, criar_categoria, criar_produto):
    categoria = criar_categoria()
    a = criar_produto(categoria, "A", preco="79.90", estoque=5)
    b = criar_produto(categoria, "B", preco="9.90", estoque=3)

    r = cliente.post("/pedidos", json=_itens((a, 2), (b, 1)), headers=cabecalho_cliente)

    assert r.status_code == 201
    corpo = r.json()
    assert corpo["status"] == "aguardando_pagamento"
    assert corpo["valor_total"] == "169.70"
    assert {i["produto_id"]: (i["quantidade"], i["preco_unitario"], i["subtotal"]) for i in corpo["itens"]} == {
        a.id: (2, "79.90", "159.80"),
        b.id: (1, "9.90", "9.90"),
    }
    assert _estoque(sessao, a) == 3
    assert _estoque(sessao, b) == 2
    assert _contagens(sessao) == (1, 2)


def test_total_usa_decimal_exato(cliente, cabecalho_cliente, criar_categoria, criar_produto):
    p = criar_produto(criar_categoria(), "Adesivo", preco="0.10", estoque=10)

    r = cliente.post("/pedidos", json=_itens((p, 3)), headers=cabecalho_cliente)

    assert r.status_code == 201
    assert r.json()["valor_total"] == "0.30"


def test_preco_gravado_nao_muda_quando_o_produto_muda(cliente, cabecalho_cliente, sessao, produto):
    cliente.post("/pedidos", json=_itens((produto, 1)), headers=cabecalho_cliente)

    sessao.expire_all()
    sessao.get(Produto, produto.id).preco = Decimal("999.00")
    sessao.commit()

    item = sessao.scalars(select(ItemPedido)).one()
    assert item.preco_unitario == Decimal("79.90")


def test_pode_comprar_todo_o_estoque(cliente, cabecalho_cliente, sessao, produto):
    r = cliente.post("/pedidos", json=_itens((produto, 5)), headers=cabecalho_cliente)

    assert r.status_code == 201
    assert _estoque(sessao, produto) == 0


# --- 409 ---------------------------------------------------------------------


def test_estoque_insuficiente_lista_o_item_e_nao_grava_nada(cliente, cabecalho_cliente, sessao, produto):
    r = cliente.post("/pedidos", json=_itens((produto, 6)), headers=cabecalho_cliente)

    assert r.status_code == 409
    corpo = r.json()
    assert corpo["type"].endswith("/erros/estoque-insuficiente")
    assert corpo["itens"] == [
        {"produto_id": produto.id, "nome": "Camiseta Corvo", "motivo": "estoque_insuficiente",
         "solicitado": 6, "disponivel": 5}
    ]
    assert _estoque(sessao, produto) == 5
    assert _contagens(sessao) == (0, 0)


def test_todos_os_problemas_aparecem_e_item_bom_nao_sofre_baixa(
    cliente, cabecalho_cliente, sessao, criar_categoria, criar_produto
):
    categoria = criar_categoria()
    bom = criar_produto(categoria, "Bom", estoque=5)
    curto = criar_produto(categoria, "Curto", estoque=1)
    inativo = criar_produto(categoria, "Inativo", ativo=False, estoque=5)
    categoria_off = criar_categoria("Escondida", ativo=False)
    escondido = criar_produto(categoria_off, "Escondido", estoque=5)

    corpo_pedido = _itens((bom, 2), (curto, 3), (inativo, 1), (escondido, 1))
    corpo_pedido["itens"].append({"produto_id": 9999, "quantidade": 1})
    r = cliente.post("/pedidos", json=corpo_pedido, headers=cabecalho_cliente)

    assert r.status_code == 409
    problemas = {i["produto_id"]: i for i in r.json()["itens"]}
    assert set(problemas) == {curto.id, inativo.id, escondido.id, 9999}
    assert problemas[curto.id]["motivo"] == "estoque_insuficiente"
    assert problemas[curto.id]["disponivel"] == 1
    assert problemas[inativo.id]["motivo"] == "indisponivel"
    assert problemas[escondido.id]["motivo"] == "indisponivel"
    assert problemas[9999]["motivo"] == "indisponivel"
    assert problemas[9999]["nome"] is None
    assert _estoque(sessao, bom) == 5
    assert _contagens(sessao) == (0, 0)


# --- 422 ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "corpo",
    [
        {"itens": []},
        {},
        {"itens": [{"produto_id": 1, "quantidade": 0}]},
        {"itens": [{"produto_id": 1, "quantidade": -1}]},
        {"itens": [{"produto_id": 1, "quantidade": 1.5}]},
        {"itens": [{"produto_id": 1, "quantidade": "2"}]},
        {"itens": [{"produto_id": 1, "quantidade": 2147483648}]},
        {"itens": [{"produto_id": 0, "quantidade": 1}]},
        {"itens": [{"produto_id": 1, "quantidade": 1}, {"produto_id": 1, "quantidade": 2}]},
        {"itens": [{"produto_id": 1, "quantidade": 1, "preco": "0.01"}]},
        {"itens": [{"produto_id": 1, "quantidade": 1}], "valor_total": "1.00"},
        {"itens": [{"produto_id": i, "quantidade": 1} for i in range(1, 52)]},
    ],
)
def test_corpo_invalido_da_422(cliente, cabecalho_cliente, sessao, corpo):
    r = cliente.post("/pedidos", json=corpo, headers=cabecalho_cliente)

    assert r.status_code == 422
    assert _contagens(sessao) == (0, 0)


def test_total_acima_do_limite_da_422_sem_gravar(cliente, cabecalho_cliente, sessao, criar_categoria, criar_produto):
    p = criar_produto(criar_categoria(), "Caro", preco="99999999.99", estoque=5)

    r = cliente.post("/pedidos", json=_itens((p, 2)), headers=cabecalho_cliente)

    assert r.status_code == 422
    assert _estoque(sessao, p) == 5
    assert _contagens(sessao) == (0, 0)


# --- Acesso ------------------------------------------------------------------


def test_sem_token_da_401(cliente, sessao, produto):
    r = cliente.post("/pedidos", json=_itens((produto, 1)))

    assert r.status_code == 401
    assert _contagens(sessao) == (0, 0)


def test_admin_nao_compra(cliente, cabecalho_admin, sessao, produto):
    r = cliente.post("/pedidos", json=_itens((produto, 1)), headers=cabecalho_admin)

    assert r.status_code == 403
    assert _estoque(sessao, produto) == 5
    assert _contagens(sessao) == (0, 0)


# --- Concorrência ------------------------------------------------------------


def test_duas_compras_da_ultima_unidade_so_uma_vence(cliente, criar_usuario, criar_categoria, criar_produto, sessao):
    p = criar_produto(criar_categoria(), "Ultima", preco="10.00", estoque=1)
    from app.core.seguranca import criar_token

    a, b = criar_usuario("cliente", "a@exemplo.com"), criar_usuario("cliente", "b@exemplo.com")
    cabecalhos = [{"Authorization": f"Bearer {criar_token(u.id, u.papel)}"} for u in (a, b)]

    def comprar(cabecalho):
        return cliente.post("/pedidos", json=_itens((p, 1)), headers=cabecalho).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codigos = sorted(pool.map(comprar, cabecalhos))

    assert codigos == [201, 409]
    assert _estoque(sessao, p) == 0
    assert _contagens(sessao) == (1, 1)


def test_muitas_compras_cruzadas_nao_vendem_alem_do_estoque(
    cliente, criar_usuario, criar_categoria, criar_produto, sessao
):
    from app.core.seguranca import criar_token

    categoria = criar_categoria()
    x = criar_produto(categoria, "X", preco="1.00", estoque=6)
    y = criar_produto(categoria, "Y", preco="1.00", estoque=6)
    usuarios = [criar_usuario("cliente", f"u{i}@exemplo.com") for i in range(10)]
    cabecalhos = [{"Authorization": f"Bearer {criar_token(u.id, u.papel)}"} for u in usuarios]

    def comprar(indice):
        # ordens opostas no corpo: a trava em ordem de id evita deadlock
        pares = [(x, 1), (y, 1)] if indice % 2 else [(y, 1), (x, 1)]
        return cliente.post("/pedidos", json=_itens(*pares), headers=cabecalhos[indice]).status_code

    with ThreadPoolExecutor(max_workers=10) as pool:
        codigos = list(pool.map(comprar, range(10)))

    assert codigos.count(201) == 6
    assert codigos.count(409) == 4
    assert _estoque(sessao, x) == 0
    assert _estoque(sessao, y) == 0
    assert _contagens(sessao) == (6, 12)
