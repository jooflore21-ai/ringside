"""Vínculos do produto com o tema (docs/specs/006-tema-wrestling, RN-12)."""

from datetime import datetime, timezone

import pytest
from sqlalchemy import func, select

from app.models import Evento, Lutador, Produto

QUANDO = datetime(2027, 12, 20, 23, tzinfo=timezone.utc)


@pytest.fixture
def cenario(sessao, criar_categoria):
    lutador = Lutador(nome_ringue="Skinner")
    evento = Evento(nome="Show de Natal", data_hora=QUANDO, local="Ginásio")
    sessao.add_all([lutador, evento])
    sessao.commit()
    categoria = criar_categoria()
    corpo = {"nome": "Caneca de Natal", "preco": "39.90", "estoque": 10, "categoria_id": categoria.id}
    return {"lutador": lutador.id, "evento": evento.id, "corpo": corpo}


def test_ca18_produto_com_dois_vinculos_aparece_nos_dois(cliente, cenario, cabecalho_admin):
    corpo = {**cenario["corpo"], "lutador_id": cenario["lutador"], "evento_id": cenario["evento"]}

    resposta = cliente.post("/produtos", json=corpo, headers=cabecalho_admin)

    assert resposta.status_code == 201
    assert (resposta.json()["lutador_id"], resposta.json()["evento_id"]) == (cenario["lutador"], cenario["evento"])
    ficha = cliente.get(f"/lutadores/{cenario['lutador']}").json()
    evento = cliente.get(f"/eventos/{cenario['evento']}").json()
    assert [p["nome"] for p in ficha["produtos"]] == ["Caneca de Natal"]
    assert [p["nome"] for p in evento["ingressos"]] == ["Caneca de Natal"]


@pytest.mark.parametrize("campo", ["evento_id", "lutador_id", "faccao_id", "cinturao_id"])
def test_ca18_vinculo_inexistente_da_422_no_campo(cliente, sessao, cenario, cabecalho_admin, campo):
    resposta = cliente.post("/produtos", json={**cenario["corpo"], campo: 999}, headers=cabecalho_admin)

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] == campo
    assert sessao.scalar(select(func.count()).select_from(Produto)) == 0


def test_ca18_edicao_preserva_o_omitido_e_remove_o_nulo(cliente, cenario, cabecalho_admin):
    criado = cliente.post(
        "/produtos", json={**cenario["corpo"], "lutador_id": cenario["lutador"], "evento_id": cenario["evento"]},
        headers=cabecalho_admin,
    ).json()

    resposta = cliente.put(
        f"/produtos/{criado['id']}", json={**cenario["corpo"], "evento_id": None}, headers=cabecalho_admin,
    )

    assert resposta.json()["evento_id"] is None
    assert resposta.json()["lutador_id"] == cenario["lutador"]
