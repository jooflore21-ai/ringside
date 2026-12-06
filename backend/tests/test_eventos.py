"""Eventos e card de lutas (docs/specs/006-tema-wrestling)."""

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select

from app.models import Cinturao, Evento, Luta, Lutador, Participante

AGORA = datetime.now(timezone.utc)


def corpo(**troca) -> dict:
    dados = {"nome": "Noite", "data_hora": "2027-05-01T20:00:00-03:00", "local": "Ginásio"}
    dados.update(troca)
    return dados


@pytest.fixture
def cenario(sessao):
    """Evento com um card de uma luta; 4 lutadores ativos, 1 inativo e um cinturão de cada divisão."""
    lutadores = [Lutador(nome_ringue=n) for n in ("Aço", "Caos", "Corvo", "Peão")]
    sumido = Lutador(nome_ringue="Sumido", ativo=False)
    simples = Cinturao(nome="Principal", divisao="simples")
    duplas = Cinturao(nome="Duplas", divisao="duplas")
    evento = Evento(nome="Noite", data_hora=AGORA + timedelta(days=10), local="Ginásio")
    sessao.add_all([*lutadores, sumido, simples, duplas, evento])
    sessao.add(Luta(evento=evento, ordem=1, tipo="simples",
                    participantes=[Participante(lutador=l) for l in lutadores[:2]]))
    sessao.commit()
    return {
        "evento": evento.id, "ids": [l.id for l in lutadores], "sumido": sumido.id,
        "simples": simples.id, "duplas": duplas.id,
    }


def card(cliente, evento_id: int) -> list:
    lutas = cliente.get(f"/eventos/{evento_id}").json()["lutas"]
    return [(l["ordem"], l["tipo"], [p["nome_ringue"] for p in l["participantes"]]) for l in lutas]


def test_ca03_separa_proximos_e_passados(cliente, sessao):
    for nome, dias, ativo in (("Longe", 30, True), ("Perto", 3, True), ("Antigo", -30, True),
                              ("Ontem", -1, True), ("Cancelado", 5, False)):
        sessao.add(Evento(nome=nome, data_hora=AGORA + timedelta(days=dias), local="Ginásio", ativo=ativo))
    sessao.commit()

    def nomes(consulta=""):
        return [e["nome"] for e in cliente.get(f"/eventos{consulta}").json()["itens"]]

    assert nomes() == ["Perto", "Longe"]
    assert nomes("?quando=passados") == ["Ontem", "Antigo"]


def test_ca04_quando_desconhecido_da_422(cliente):
    resposta = cliente.get("/eventos?quando=amanha")

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] == "quando"


def test_ca08_detalhe_com_card_e_ingressos(cliente, cenario, criar_categoria, criar_produto):
    categoria = criar_categoria("Ingressos")
    criar_produto(categoria, "Cadeira", evento_id=cenario["evento"])
    criar_produto(categoria, "Fora", ativo=False, evento_id=cenario["evento"])

    pagina = cliente.get(f"/eventos/{cenario['evento']}").json()

    assert card(cliente, cenario["evento"]) == [(1, "simples", ["Aço", "Caos"])]
    assert [p["nome"] for p in pagina["ingressos"]] == ["Cadeira"]
    assert cliente.get("/eventos/999").status_code == 404


def test_ca09_a_ca11_crud_do_evento(cliente, cabecalho_admin):
    criado = cliente.post("/eventos", json=corpo(), headers=cabecalho_admin)
    assert criado.status_code == 201 and criado.json()["lutas"] == []
    evento = criado.json()["id"]

    sem_fuso = cliente.post("/eventos", json=corpo(data_hora="2027-05-01T20:00:00"), headers=cabecalho_admin)
    assert sem_fuso.status_code == 422
    assert sem_fuso.json()["erros"][0]["campo"] == "data_hora"
    assert cliente.put("/eventos/999", json=corpo(), headers=cabecalho_admin).status_code == 404
    editado = cliente.put(f"/eventos/{evento}", json=corpo(local="Arena"), headers=cabecalho_admin)
    assert editado.json()["local"] == "Arena"

    assert cliente.delete(f"/eventos/{evento}", headers=cabecalho_admin).status_code == 204
    assert cliente.get(f"/eventos/{evento}").status_code == 404
    assert cliente.get(f"/admin/eventos/{evento}", headers=cabecalho_admin).json()["ativo"] is False
    assert cliente.get("/admin/eventos", headers=cabecalho_admin).json()["total"] == 1


def test_ca13_card_novo_substitui_o_antigo_na_ordem_enviada(cliente, sessao, cenario, cabecalho_admin):
    aco, caos, corvo, peao = cenario["ids"]
    novo = {"lutas": [
        {"tipo": "triple_threat", "lutador_ids": [corvo, peao, aco], "cinturao_id": cenario["simples"]},
        {"tipo": "duplas", "times": [[corvo, caos], [peao, aco]], "cinturao_id": cenario["duplas"]},
    ]}

    resposta = cliente.put(f"/eventos/{cenario['evento']}/lutas", json=novo, headers=cabecalho_admin)

    assert resposta.status_code == 200
    assert card(cliente, cenario["evento"]) == [
        (1, "triple_threat", ["Aço", "Corvo", "Peão"]),
        (2, "duplas", ["Caos", "Corvo", "Aço", "Peão"]),
    ]
    sessao.expire_all()
    assert sessao.scalar(select(func.count()).select_from(Participante)) == 7


def test_ca22_card_de_duplas_guarda_os_times(cliente, cenario, cabecalho_admin):
    aco, caos, corvo, peao = cenario["ids"]

    resposta = cliente.put(
        f"/eventos/{cenario['evento']}/lutas", json={"lutas": [{"tipo": "duplas", "times": [[peao, caos], [aco, corvo]]}]},
        headers=cabecalho_admin,
    )

    participantes = resposta.json()["lutas"][0]["participantes"]
    assert [(p["nome_ringue"], p["time"]) for p in participantes] == [
        ("Caos", 1), ("Peão", 1), ("Aço", 2), ("Corvo", 2),
    ]


@pytest.mark.parametrize("tipo, cinturao", [("duplas", "simples"), ("simples", "duplas"), ("triple_threat", "duplas")])
def test_ca23_qualquer_cinturao_vale_em_qualquer_luta(cliente, cenario, cabecalho_admin, tipo, cinturao):
    ids = cenario["ids"]
    elenco = {"times": [ids[:2], ids[2:]]} if tipo == "duplas" else {"lutador_ids": ids[:3 if tipo == "triple_threat" else 2]}

    resposta = cliente.put(
        f"/eventos/{cenario['evento']}/lutas",
        json={"lutas": [{"tipo": tipo, "cinturao_id": cenario[cinturao], **elenco}]}, headers=cabecalho_admin,
    )

    assert resposta.status_code == 200


def test_ca13_card_vazio_limpa(cliente, cenario, cabecalho_admin):
    cliente.put(f"/eventos/{cenario['evento']}/lutas", json={"lutas": []}, headers=cabecalho_admin)

    assert card(cliente, cenario["evento"]) == []


@pytest.mark.parametrize("luta, campo", [
    ({"tipo": "simples", "lutador_ids": [0]}, "lutador_ids"),
    ({"tipo": "simples", "lutador_ids": [0, 1, 2]}, "lutador_ids"),
    ({"tipo": "triple_threat", "lutador_ids": [0, 1]}, "lutador_ids"),
    ({"tipo": "simples", "lutador_ids": [0, 0]}, "lutador_ids"),
    ({"tipo": "simples", "lutador_ids": [0, "sumido"]}, "lutador_ids"),
    ({"tipo": "simples", "lutador_ids": [0, 1], "times": [[0], [1]]}, "times"),
    ({"tipo": "duplas", "lutador_ids": [0, 1, 2, 3]}, "lutador_ids"),
    ({"tipo": "duplas"}, "times"),
    ({"tipo": "duplas", "times": [[0, 1, 2], [3]]}, "times"),
    ({"tipo": "duplas", "times": [[0, 1], [1, 2]]}, "times"),
    ({"tipo": "duplas", "times": [[0, 1], [2, "sumido"]]}, "times"),
])
def test_ca14_card_invalido_aponta_a_luta_e_preserva_o_antigo(cliente, cenario, cabecalho_admin, luta, campo):
    def real(valor):
        return cenario[valor] if isinstance(valor, str) else cenario["ids"][valor]

    errada = {**luta}
    if "lutador_ids" in luta:
        errada["lutador_ids"] = [real(v) for v in luta["lutador_ids"]]
    if "times" in luta:
        errada["times"] = [[real(v) for v in time] for time in luta["times"]]
    certa = {"tipo": "simples", "lutador_ids": cenario["ids"][2:]}

    resposta = cliente.put(
        f"/eventos/{cenario['evento']}/lutas", json={"lutas": [certa, errada]}, headers=cabecalho_admin,
    )

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] == f"lutas.1.{campo}"
    assert card(cliente, cenario["evento"]) == [(1, "simples", ["Aço", "Caos"])]


def test_ca14_mais_de_quinze_lutas_da_422(cliente, cenario, cabecalho_admin):
    luta = {"tipo": "simples", "lutador_ids": cenario["ids"][:2]}

    resposta = cliente.put(
        f"/eventos/{cenario['evento']}/lutas", json={"lutas": [luta] * 16}, headers=cabecalho_admin,
    )

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] == "lutas"
    assert len(card(cliente, cenario["evento"])) == 1


def test_card_de_evento_inexistente_da_404(cliente, cabecalho_admin):
    assert cliente.put("/eventos/999/lutas", json={"lutas": []}, headers=cabecalho_admin).status_code == 404


def test_ca19_escrita_exige_administrador(cliente, cenario, cabecalho_cliente):
    base = f"/eventos/{cenario['evento']}"

    for cabecalho, esperado in (({}, 401), (cabecalho_cliente, 403)):
        assert cliente.post("/eventos", json=corpo(), headers=cabecalho).status_code == esperado
        assert cliente.put(f"{base}/lutas", json={"lutas": []}, headers=cabecalho).status_code == esperado
        assert cliente.delete(base, headers=cabecalho).status_code == esperado
    assert len(card(cliente, cenario["evento"])) == 1
