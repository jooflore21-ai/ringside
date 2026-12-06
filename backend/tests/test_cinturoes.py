"""Cinturões e reinados (docs/specs/006-tema-wrestling)."""

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select

from app.models import Cinturao, Evento, Faccao, Luta, Lutador, Reinado, ReinadoLutador

INICIO = datetime(2026, 1, 10, 23, tzinfo=timezone.utc)


@pytest.fixture
def cenario(sessao):
    """Um cinturão de cada divisão, uma facção com 2 ativos e 1 inativo, e o campeão de simples."""
    faccao = Faccao(nome="Bando", membros=[
        Lutador(nome_ringue="Corvo"), Lutador(nome_ringue="Caos"), Lutador(nome_ringue="Velho", ativo=False),
    ])
    solo = Lutador(nome_ringue="Skinner")
    simples = Cinturao(nome="Principal", divisao="simples")
    duplas = Cinturao(nome="Duplas", divisao="duplas")
    sessao.add_all([faccao, solo, simples, duplas])
    sessao.add(Reinado(cinturao=simples, inicio=INICIO, campeoes=[ReinadoLutador(lutador=solo)]))
    sessao.commit()
    corvo = sessao.scalar(select(Lutador).where(Lutador.nome_ringue == "Corvo"))
    return {"faccao": faccao.id, "solo": solo.id, "corvo": corvo.id, "simples": simples.id, "duplas": duplas.id}


def total_de_reinados(sessao) -> int:
    sessao.expire_all()
    return sessao.scalar(select(func.count()).select_from(Reinado))


def campeoes(reinado: dict) -> list[str]:
    return [c["nome_ringue"] for c in reinado["campeoes"]]


def test_ca02_lista_traz_o_campeao_atual(cliente, cenario):
    itens = cliente.get("/cinturoes").json()["itens"]

    assert [(c["nome"], c["campeao_atual"] and campeoes(c["campeao_atual"])) for c in itens] == [
        ("Duplas", None), ("Principal", ["Skinner"]),
    ]


def test_ca15_coroar_em_simples_encerra_o_reinado_anterior(cliente, cenario, cabecalho_admin):
    resposta = cliente.post(
        f"/cinturoes/{cenario['simples']}/campeao", json={"lutador_id": cenario["corvo"]},
        headers=cabecalho_admin,
    )

    assert resposta.status_code == 200
    atual, anterior = resposta.json()["reinados"]
    assert campeoes(atual) == ["Corvo"] and atual["fim"] is None
    assert campeoes(anterior) == ["Skinner"] and anterior["fim"] == atual["inicio"]
    assert campeoes(resposta.json()["campeao_atual"]) == ["Corvo"]


def test_ca16_coroar_em_duplas_grava_os_membros_ativos_daquele_momento(cliente, sessao, cenario, cabecalho_admin):
    resposta = cliente.post(
        f"/cinturoes/{cenario['duplas']}/campeao", json={"faccao_id": cenario["faccao"]},
        headers=cabecalho_admin,
    )

    assert campeoes(resposta.json()["campeao_atual"]) == ["Caos", "Corvo"]
    assert resposta.json()["campeao_atual"]["faccao"]["nome"] == "Bando"

    # Quem sai da facção continua no retrato do reinado.
    sessao.get(Lutador, cenario["corvo"]).faccao_id = None
    sessao.commit()
    depois = cliente.get(f"/cinturoes/{cenario['duplas']}").json()
    assert campeoes(depois["campeao_atual"]) == ["Caos", "Corvo"]


def test_ca16_faccao_com_menos_de_dois_ativos_da_422(cliente, sessao, cenario, cabecalho_admin):
    sessao.get(Lutador, cenario["corvo"]).ativo = False
    sessao.commit()

    resposta = cliente.post(
        f"/cinturoes/{cenario['duplas']}/campeao", json={"faccao_id": cenario["faccao"]},
        headers=cabecalho_admin,
    )

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] == "faccao_id"
    assert total_de_reinados(sessao) == 1


@pytest.mark.parametrize("belt, corpo, campo", [
    ("simples", {"faccao_id": "faccao"}, "faccao_id"),
    ("simples", {}, "lutador_id"),
    ("duplas", {"lutador_id": "corvo"}, "lutador_id"),
    ("simples", {"lutador_id": "corvo", "inicio": "2025-12-01T00:00:00Z"}, "inicio"),
    ("simples", {"lutador_id": "corvo", "inicio": "futuro"}, "inicio"),
])
def test_ca17_coroacao_invalida_da_422_e_nada_muda(cliente, sessao, cenario, cabecalho_admin, belt, corpo, campo):
    futuro = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    dados = {k: futuro if v == "futuro" else cenario.get(v, v) for k, v in corpo.items()}

    resposta = cliente.post(f"/cinturoes/{cenario[belt]}/campeao", json=dados, headers=cabecalho_admin)

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] == campo
    assert total_de_reinados(sessao) == 1


def test_ca17_vagar_encerra_e_vagar_de_novo_da_409(cliente, sessao, cenario, cabecalho_admin):
    url = f"/cinturoes/{cenario['simples']}/vagar"

    primeira = cliente.post(url, headers=cabecalho_admin)
    segunda = cliente.post(url, headers=cabecalho_admin)

    assert primeira.status_code == 200 and primeira.json()["campeao_atual"] is None
    assert len(primeira.json()["reinados"]) == 1
    assert segunda.status_code == 409
    assert total_de_reinados(sessao) == 1


def test_rn10_titulo_vago_nao_aceita_inicio_dentro_do_ultimo_reinado(cliente, cenario, cabecalho_admin):
    cliente.post(f"/cinturoes/{cenario['simples']}/vagar", headers=cabecalho_admin)

    resposta = cliente.post(
        f"/cinturoes/{cenario['simples']}/campeao",
        json={"lutador_id": cenario["corvo"], "inicio": "2026-02-01T00:00:00Z"}, headers=cabecalho_admin,
    )

    assert resposta.status_code == 422


def test_ca09_a_ca11_crud_do_cinturao(cliente, cenario, cabecalho_admin):
    corpo = {"nome": "Intercontinental", "divisao": "simples"}
    criado = cliente.post("/cinturoes", json=corpo, headers=cabecalho_admin)
    assert criado.status_code == 201 and criado.json()["campeao_atual"] is None
    novo = criado.json()["id"]

    repetido = cliente.post("/cinturoes", json={**corpo, "nome": "principal"}, headers=cabecalho_admin)
    assert repetido.status_code == 409
    invalido = cliente.post("/cinturoes", json={"nome": "X1", "divisao": "trios"}, headers=cabecalho_admin)
    assert invalido.status_code == 422
    assert cliente.put("/cinturoes/999", json=corpo, headers=cabecalho_admin).status_code == 404
    assert cliente.put(f"/cinturoes/{novo}", json={**corpo, "divisao": "duplas"}, headers=cabecalho_admin).status_code == 200

    assert cliente.delete(f"/cinturoes/{novo}", headers=cabecalho_admin).status_code == 204
    assert cliente.get(f"/cinturoes/{novo}").status_code == 404
    assert cliente.get(f"/admin/cinturoes/{novo}", headers=cabecalho_admin).status_code == 200
    assert cliente.get("/admin/cinturoes", headers=cabecalho_admin).json()["total"] == 3


def test_ca16_faccao_com_cinco_membros_tem_cinco_campeoes(cliente, sessao, cenario, cabecalho_admin):
    faccao = sessao.get(Faccao, cenario["faccao"])
    faccao.membros.extend(Lutador(nome_ringue=f"Extra {n}") for n in range(3))
    sessao.commit()

    resposta = cliente.post(
        f"/cinturoes/{cenario['duplas']}/campeao", json={"faccao_id": cenario["faccao"]}, headers=cabecalho_admin,
    )

    assert len(resposta.json()["campeao_atual"]["campeoes"]) == 5


def test_ca24_estar_em_um_card_nao_trava_a_divisao(cliente, sessao, cenario, cabecalho_admin):
    evento = Evento(nome="Noite", data_hora=INICIO, local="Ginásio")
    sessao.add(Luta(evento=evento, ordem=1, tipo="simples", cinturao_id=cenario["duplas"]))
    sessao.commit()

    resposta = cliente.put(
        f"/cinturoes/{cenario['duplas']}", json={"nome": "Duplas", "divisao": "simples"}, headers=cabecalho_admin,
    )

    assert resposta.status_code == 200


def test_ca24_divisao_nao_muda_depois_de_ter_campeao(cliente, cenario, cabecalho_admin):
    resposta = cliente.put(
        f"/cinturoes/{cenario['simples']}", json={"nome": "Principal", "divisao": "duplas"},
        headers=cabecalho_admin,
    )

    assert resposta.status_code == 409


def test_ca19_escrita_e_coroacao_exigem_administrador(cliente, sessao, cenario, cabecalho_cliente):
    base = f"/cinturoes/{cenario['simples']}"

    for cabecalho, esperado in (({}, 401), (cabecalho_cliente, 403)):
        assert cliente.post("/cinturoes", json={"nome": "Novo", "divisao": "simples"}, headers=cabecalho).status_code == esperado
        assert cliente.post(f"{base}/campeao", json={"lutador_id": cenario["corvo"]}, headers=cabecalho).status_code == esperado
        assert cliente.post(f"{base}/vagar", headers=cabecalho).status_code == esperado
        assert cliente.delete(base, headers=cabecalho).status_code == esperado
    assert total_de_reinados(sessao) == 1
