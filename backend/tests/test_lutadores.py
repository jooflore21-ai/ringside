"""Lutadores (docs/specs/006-tema-wrestling)."""

from datetime import datetime, timezone

import pytest
from sqlalchemy import func, select

from app.models import (
    Cinturao, Evento, Faccao, Luta, Lutador, Participante, Reinado, ReinadoLutador,
)

QUANDO = datetime(2026, 1, 10, 23, tzinfo=timezone.utc)


def corpo(**troca) -> dict:
    dados = {"nome_ringue": "Corvo Negro", "alinhamento": "heel"}
    dados.update(troca)
    return dados


@pytest.fixture
def criar_faccao(sessao):
    def _criar(nome="Bando do Corvo", ativo=True):
        faccao = Faccao(nome=nome, ativo=ativo)
        sessao.add(faccao)
        sessao.commit()
        return faccao

    return _criar


@pytest.fixture
def criar_lutador(sessao):
    def _criar(nome="Corvo Negro", alinhamento="heel", ativo=True, faccao=None):
        lutador = Lutador(nome_ringue=nome, alinhamento=alinhamento, ativo=ativo, faccao=faccao)
        sessao.add(lutador)
        sessao.commit()
        return lutador

    return _criar


def nomes(resposta) -> list[str]:
    return [item["nome_ringue"] for item in resposta.json()["itens"]]


def test_ca01_lista_so_ativos_em_ordem_e_paginada(cliente, criar_lutador):
    criar_lutador("Peão Bravo")
    criar_lutador("Corvo Negro")
    criar_lutador("Sumido", ativo=False)

    resposta = cliente.get("/lutadores?tamanho=1&pagina=2")

    assert resposta.status_code == 200
    assert resposta.json()["total"] == 2
    assert nomes(resposta) == ["Peão Bravo"]


def test_ca01_busca_sem_acento_e_filtros_combinados(cliente, criar_lutador, criar_faccao):
    faccao = criar_faccao()
    criar_lutador("Gaúcho de Aço", "face")
    criar_lutador("Corvo Negro", "heel", faccao=faccao)
    criar_lutador("Doutor Caos", "heel")

    assert nomes(cliente.get("/lutadores?busca=GAUCHO")) == ["Gaúcho de Aço"]
    assert nomes(cliente.get("/lutadores?alinhamento=heel")) == ["Corvo Negro", "Doutor Caos"]
    assert nomes(cliente.get(f"/lutadores?alinhamento=heel&faccao={faccao.id}")) == ["Corvo Negro"]
    assert nomes(cliente.get("/lutadores?busca=%25")) == []


@pytest.mark.parametrize("consulta, campo", [("tamanho=0", "tamanho"), ("alinhamento=neutro", "alinhamento")])
def test_ca04_parametro_invalido_da_422(cliente, consulta, campo):
    resposta = cliente.get(f"/lutadores?{consulta}")

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] == campo


def test_ca05_ficha_com_faccao_titulos_lutas_e_produtos(
    cliente, sessao, criar_lutador, criar_faccao, criar_categoria, criar_produto,
):
    faccao = criar_faccao()
    lutador = criar_lutador(faccao=faccao)
    cinturao = Cinturao(nome="Principal", divisao="simples")
    evento = Evento(nome="Noite", data_hora=QUANDO, local="Ginásio")
    sessao.add_all([cinturao, evento])
    sessao.add(Reinado(cinturao=cinturao, inicio=QUANDO, campeoes=[ReinadoLutador(lutador_id=lutador.id)]))
    sessao.add(Luta(evento=evento, ordem=1, tipo="simples", cinturao=cinturao,
                    participantes=[Participante(lutador_id=lutador.id)]))
    sessao.commit()
    categoria = criar_categoria()
    criar_produto(categoria, "Máscara", lutador_id=lutador.id)
    criar_produto(categoria, "Fora de linha", ativo=False, lutador_id=lutador.id)

    ficha = cliente.get(f"/lutadores/{lutador.id}").json()

    assert ficha["faccao"]["nome"] == "Bando do Corvo"
    assert [(t["cinturao"]["nome"], t["fim"]) for t in ficha["titulos"]] == [("Principal", None)]
    assert [(l["evento"]["nome"], l["cinturao"]["nome"]) for l in ficha["lutas"]] == [("Noite", "Principal")]
    assert [p["nome"] for p in ficha["produtos"]] == ["Máscara"]


def test_ca05_inativo_ou_inexistente_da_404_no_publico(cliente, criar_lutador, cabecalho_admin):
    lutador = criar_lutador(ativo=False)

    assert cliente.get(f"/lutadores/{lutador.id}").status_code == 404
    assert cliente.get("/lutadores/999").status_code == 404
    assert cliente.get(f"/admin/lutadores/{lutador.id}", headers=cabecalho_admin).status_code == 200
    assert cliente.get("/admin/lutadores", headers=cabecalho_admin).json()["total"] == 1


def test_ca09_cria_lutador(cliente, criar_faccao, cabecalho_admin):
    faccao = criar_faccao()

    resposta = cliente.post("/lutadores", json=corpo(faccao_id=faccao.id, bio="  "), headers=cabecalho_admin)

    assert resposta.status_code == 201
    assert resposta.json()["faccao"]["id"] == faccao.id
    assert resposta.json()["bio"] is None


def test_ca09_nome_repetido_da_409_e_campo_invalido_422(cliente, criar_lutador, cabecalho_admin):
    criar_lutador("Corvo Negro")

    assert cliente.post("/lutadores", json=corpo(nome_ringue="corvo negro"), headers=cabecalho_admin).status_code == 409
    resposta = cliente.post("/lutadores", json=corpo(nome_ringue="x", foto_url="ftp://a"), headers=cabecalho_admin)
    assert resposta.status_code == 422
    assert {e["campo"] for e in resposta.json()["erros"]} == {"nome_ringue", "foto_url"}


def test_ca10_edita_e_inexistente_da_404(cliente, criar_lutador, cabecalho_admin):
    lutador = criar_lutador()

    resposta = cliente.put(f"/lutadores/{lutador.id}", json=corpo(alinhamento="face"), headers=cabecalho_admin)

    assert resposta.status_code == 200
    assert resposta.json()["alinhamento"] == "face"
    assert cliente.put("/lutadores/999", json=corpo(), headers=cabecalho_admin).status_code == 404


def test_ca11_desativa_some_do_publico_e_reativa(cliente, criar_lutador, cabecalho_admin):
    lutador = criar_lutador()

    assert cliente.delete(f"/lutadores/{lutador.id}", headers=cabecalho_admin).status_code == 204
    assert cliente.get("/lutadores").json()["total"] == 0
    cliente.put(f"/lutadores/{lutador.id}", json=corpo(ativo=True), headers=cabecalho_admin)
    assert cliente.get("/lutadores").json()["total"] == 1


def test_ca12_faccao_inexistente_ou_inativa_da_422(cliente, criar_faccao, cabecalho_admin):
    inativa = criar_faccao(ativo=False)

    for faccao_id in (999, inativa.id):
        resposta = cliente.post("/lutadores", json=corpo(faccao_id=faccao_id), headers=cabecalho_admin)
        assert resposta.status_code == 422
        assert resposta.json()["erros"][0]["campo"] == "faccao_id"


def test_rn05_quem_ja_esta_em_faccao_inativa_pode_ser_editado(cliente, criar_lutador, criar_faccao, cabecalho_admin):
    faccao = criar_faccao(ativo=False)
    lutador = criar_lutador(faccao=faccao)

    resposta = cliente.put(f"/lutadores/{lutador.id}", json=corpo(faccao_id=faccao.id), headers=cabecalho_admin)

    assert resposta.status_code == 200
    assert resposta.json()["faccao"] == {"id": faccao.id, "nome": "Bando do Corvo", "ativo": False}


def test_ca19_escrita_exige_administrador(cliente, sessao, criar_lutador, cabecalho_cliente):
    lutador = criar_lutador()

    for cabecalho, esperado in (({}, 401), (cabecalho_cliente, 403)):
        assert cliente.post("/lutadores", json=corpo(nome_ringue="Novo"), headers=cabecalho).status_code == esperado
        assert cliente.put(f"/lutadores/{lutador.id}", json=corpo(), headers=cabecalho).status_code == esperado
        assert cliente.delete(f"/lutadores/{lutador.id}", headers=cabecalho).status_code == esperado
        assert cliente.get("/admin/lutadores", headers=cabecalho).status_code == esperado
    assert sessao.scalar(select(func.count()).select_from(Lutador)) == 1
