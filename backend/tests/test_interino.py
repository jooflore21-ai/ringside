"""Campeão interino e unificação (docs/specs/006-tema-wrestling, RN-18 a RN-21)."""

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select

from app.models import Cinturao, Faccao, Lutador, Reinado, ReinadoLutador

INICIO = datetime(2026, 1, 10, 23, tzinfo=timezone.utc)


@pytest.fixture
def cenario(sessao):
    """Cinturão de simples com campeão, um de duplas com a facção A campeã e um vago."""
    campeao, reserva, terceiro = (Lutador(nome_ringue=n) for n in ("Campeão", "Reserva", "Terceiro"))
    a = Faccao(nome="A", membros=[Lutador(nome_ringue="A1"), Lutador(nome_ringue="A2")])
    b = Faccao(nome="B", membros=[Lutador(nome_ringue="B1"), Lutador(nome_ringue="B2")])
    simples = Cinturao(nome="Principal", divisao="simples")
    duplas = Cinturao(nome="Duplas", divisao="duplas")
    vago = Cinturao(nome="Vago", divisao="simples")
    sessao.add_all([campeao, reserva, terceiro, a, b, simples, duplas, vago])
    sessao.add(Reinado(cinturao=simples, inicio=INICIO, campeoes=[ReinadoLutador(lutador=campeao)]))
    sessao.add(Reinado(cinturao=duplas, faccao=a, inicio=INICIO,
                       campeoes=[ReinadoLutador(lutador=m) for m in a.membros]))
    sessao.commit()
    return {
        "campeao": campeao.id, "reserva": reserva.id, "terceiro": terceiro.id, "a": a.id, "b": b.id,
        "simples": simples.id, "duplas": duplas.id, "vago": vago.id,
    }


@pytest.fixture
def agir(cliente, cabecalho_admin):
    def _agir(cinturao: int, acao: str, corpo: dict | None = None):
        return cliente.post(f"/cinturoes/{cinturao}/{acao}", json=corpo, headers=cabecalho_admin)

    return _agir


def quem(reinado: dict | None):
    return reinado and [c["nome_ringue"] for c in reinado["campeoes"]]


def interinar(agir, cenario, lutador="reserva", **extra):
    return agir(cenario["simples"], "interino", {"lutador_id": cenario[lutador], **extra})


def test_ca25_interino_corre_junto_com_o_campeao(cliente, cenario, agir):
    resposta = interinar(agir, cenario)

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert quem(corpo["campeao_atual"]) == ["Campeão"]
    assert quem(corpo["campeao_interino"]) == ["Reserva"]
    assert [r["fim"] for r in corpo["reinados"]] == [None, None]
    lista = cliente.get("/cinturoes").json()["itens"]
    principal = next(c for c in lista if c["nome"] == "Principal")
    assert quem(principal["campeao_interino"]) == ["Reserva"]
    titulo = cliente.get(f"/lutadores/{cenario['reserva']}").json()["titulos"][0]
    assert titulo["interino"] is True and titulo["unificado_em"] is None


def test_ca25_interino_de_duplas_e_outra_faccao(cenario, agir):
    resposta = agir(cenario["duplas"], "interino", {"faccao_id": cenario["b"]})

    assert quem(resposta.json()["campeao_interino"]) == ["B1", "B2"]
    assert resposta.json()["campeao_atual"]["faccao"]["nome"] == "A"


def test_ca26_sem_campeao_da_409(cenario, agir):
    assert agir(cenario["vago"], "interino", {"lutador_id": cenario["reserva"]}).status_code == 409


@pytest.mark.parametrize("belt, corpo, campo", [
    ("simples", {"lutador_id": "campeao"}, "lutador_id"),
    ("duplas", {"faccao_id": "a"}, "faccao_id"),
    ("simples", {"lutador_id": "reserva", "inicio": "2025-01-01T00:00:00Z"}, "inicio"),
])
def test_ca26_interino_invalido_da_422(cenario, agir, belt, corpo, campo):
    dados = {k: cenario.get(v, v) for k, v in corpo.items()}

    resposta = agir(cenario[belt], "interino", dados)

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] == campo


def test_ca26_segundo_interino_encerra_o_anterior(cenario, agir):
    interinar(agir, cenario)

    corpo = interinar(agir, cenario, "terceiro").json()

    assert quem(corpo["campeao_interino"]) == ["Terceiro"]
    anterior = next(r for r in corpo["reinados"] if quem(r) == ["Reserva"])
    assert anterior["fim"] == corpo["campeao_interino"]["inicio"]


def test_ca27_campeao_vence_e_o_reinado_dele_nao_muda(cenario, agir):
    antes = interinar(agir, cenario).json()["campeao_atual"]

    corpo = agir(cenario["simples"], "unificar", {"vencedor": "campeao"}).json()

    assert corpo["campeao_atual"] == antes
    assert corpo["campeao_interino"] is None
    assert next(r for r in corpo["reinados"] if quem(r) == ["Reserva"])["fim"] is not None


def test_ca28_interino_vence_e_o_reinado_dele_continua(cenario, agir):
    antes = interinar(agir, cenario).json()["campeao_interino"]

    corpo = agir(cenario["simples"], "unificar", {"vencedor": "interino"}).json()

    atual = corpo["campeao_atual"]
    assert (atual["id"], atual["inicio"], atual["fim"]) == (antes["id"], antes["inicio"], None)
    assert atual["interino"] is True and atual["unificado_em"] is not None
    assert corpo["campeao_interino"] is None
    assert next(r for r in corpo["reinados"] if quem(r) == ["Campeão"])["fim"] == atual["unificado_em"]


def test_ca28_depois_da_unificacao_o_novo_reinado_nao_volta_no_tempo(cenario, agir):
    interinar(agir, cenario, inicio="2026-02-01T00:00:00Z")
    agir(cenario["simples"], "unificar", {"vencedor": "interino"})

    cedo = agir(cenario["simples"], "campeao", {"lutador_id": cenario["terceiro"], "inicio": "2026-03-01T00:00:00Z"})
    agora = agir(cenario["simples"], "campeao", {"lutador_id": cenario["terceiro"]})

    assert cedo.status_code == 422
    assert agora.status_code == 200


def test_ca29_coroar_com_interino_em_aberto_da_409(cenario, agir):
    interinar(agir, cenario)

    resposta = agir(cenario["simples"], "campeao", {"lutador_id": cenario["terceiro"]})

    assert resposta.status_code == 409


def test_ca29_vagar_promove_o_interino(cenario, agir):
    interinar(agir, cenario)

    corpo = agir(cenario["simples"], "vagar").json()

    assert quem(corpo["campeao_atual"]) == ["Reserva"]
    assert corpo["campeao_atual"]["unificado_em"] is not None
    assert corpo["campeao_interino"] is None


def test_ca29_encerrar_o_interinato_mantem_o_campeao(cenario, agir):
    interinar(agir, cenario)

    corpo = agir(cenario["simples"], "interino/encerrar").json()

    assert quem(corpo["campeao_atual"]) == ["Campeão"]
    assert corpo["campeao_interino"] is None


@pytest.mark.parametrize("acao, corpo", [("unificar", {"vencedor": "campeao"}), ("interino/encerrar", None)])
def test_sem_interino_da_409(cenario, agir, acao, corpo):
    assert agir(cenario["simples"], acao, corpo).status_code == 409


def test_ca19_interinato_exige_administrador(cliente, sessao, cenario, cabecalho_cliente):
    base = f"/cinturoes/{cenario['simples']}"

    for cabecalho, esperado in (({}, 401), (cabecalho_cliente, 403)):
        assert cliente.post(f"{base}/interino", json={"lutador_id": cenario["reserva"]}, headers=cabecalho).status_code == esperado
        assert cliente.post(f"{base}/unificar", json={"vencedor": "campeao"}, headers=cabecalho).status_code == esperado
        assert cliente.post(f"{base}/interino/encerrar", headers=cabecalho).status_code == esperado
    assert sessao.scalar(select(func.count()).select_from(Reinado)) == 2
