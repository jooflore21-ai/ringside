"""Facções (docs/specs/006-tema-wrestling)."""

from datetime import datetime, timezone

from sqlalchemy import func, select

from app.models import Cinturao, Faccao, Lutador, Reinado

QUANDO = datetime(2026, 1, 10, 23, tzinfo=timezone.utc)


def faccao_com_membros(sessao, nome="Bando do Corvo", ativo=True) -> Faccao:
    faccao = Faccao(nome=nome, ativo=ativo)
    faccao.membros = [
        Lutador(nome_ringue=f"{nome} A"),
        Lutador(nome_ringue=f"{nome} B", ativo=False),
    ]
    sessao.add(faccao)
    sessao.commit()
    return faccao


def test_ca02_lista_so_ativas_contando_membros_ativos(cliente, sessao):
    faccao_com_membros(sessao)
    faccao_com_membros(sessao, "Antiga", ativo=False)

    resposta = cliente.get("/faccoes").json()

    assert resposta["total"] == 1
    assert resposta["itens"][0]["total_membros"] == 1


def test_ca06_detalhe_com_membros_titulos_e_produtos(cliente, sessao, criar_categoria, criar_produto):
    faccao = faccao_com_membros(sessao)
    cinturao = Cinturao(nome="Duplas", divisao="duplas")
    sessao.add(Reinado(cinturao=cinturao, faccao=faccao, inicio=QUANDO))
    sessao.commit()
    criar_produto(criar_categoria(), "Camiseta do Bando", faccao_id=faccao.id)

    pagina = cliente.get(f"/faccoes/{faccao.id}").json()

    assert [(m["nome_ringue"], m["ativo"]) for m in pagina["membros"]] == [
        ("Bando do Corvo A", True), ("Bando do Corvo B", False),
    ]
    assert pagina["titulos"][0]["cinturao"]["nome"] == "Duplas"
    assert [p["nome"] for p in pagina["produtos"]] == ["Camiseta do Bando"]


def test_ca09_a_ca11_crud_da_faccao(cliente, sessao, cabecalho_admin):
    criada = cliente.post("/faccoes", json={"nome": "Irmandade"}, headers=cabecalho_admin)
    assert criada.status_code == 201
    faccao_id = criada.json()["id"]

    repetida = cliente.post("/faccoes", json={"nome": "IRMANDADE"}, headers=cabecalho_admin)
    assert repetida.status_code == 409
    assert cliente.post("/faccoes", json={"nome": "I"}, headers=cabecalho_admin).status_code == 422
    assert cliente.put("/faccoes/999", json={"nome": "Outra"}, headers=cabecalho_admin).status_code == 404

    editada = cliente.put(f"/faccoes/{faccao_id}", json={"nome": "Irmandade do Oeste"}, headers=cabecalho_admin)
    assert editada.json()["nome"] == "Irmandade do Oeste"

    assert cliente.delete(f"/faccoes/{faccao_id}", headers=cabecalho_admin).status_code == 204
    assert cliente.get(f"/faccoes/{faccao_id}").status_code == 404
    assert cliente.get(f"/admin/faccoes/{faccao_id}", headers=cabecalho_admin).json()["ativo"] is False
    assert cliente.get("/admin/faccoes", headers=cabecalho_admin).json()["total"] == 1


def test_rn05_desativar_faccao_mantem_o_vinculo_dos_membros(cliente, sessao, cabecalho_admin):
    faccao = faccao_com_membros(sessao)

    cliente.delete(f"/faccoes/{faccao.id}", headers=cabecalho_admin)

    sessao.expire_all()
    assert sessao.scalar(select(func.count()).select_from(Lutador).where(Lutador.faccao_id == faccao.id)) == 2


def test_ca19_escrita_exige_administrador(cliente, sessao, cabecalho_cliente):
    faccao = faccao_com_membros(sessao)

    for cabecalho, esperado in (({}, 401), (cabecalho_cliente, 403)):
        assert cliente.post("/faccoes", json={"nome": "Nova"}, headers=cabecalho).status_code == esperado
        assert cliente.delete(f"/faccoes/{faccao.id}", headers=cabecalho).status_code == esperado
    assert sessao.scalar(select(func.count()).select_from(Faccao)) == 1
