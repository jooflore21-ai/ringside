"""Defeitos corrigidos na fase 7 (docs/specs/007-qualidade, CA-24 a CA-30)."""

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select, text

from app.repositorios.produtos import contem
from app.models import Cinturao, Evento, Faccao, Luta, Lutador, Participante, Pedido, Produto, Reinado, ReinadoLutador

INICIO = datetime(2026, 1, 10, 23, tzinfo=timezone.utc)


def _reinados(sessao) -> int:
    return sessao.scalar(select(func.count()).select_from(Reinado))


def test_ca24_cancelamento_pendente_impede_avancar(
    cliente, sessao, cabecalho_admin, criar_usuario, criar_categoria, criar_produto, criar_pedido,
):
    produto = criar_produto(criar_categoria())
    pedido = criar_pedido(criar_usuario("cliente", "dono@exemplo.com"), [(produto, 1)], status="pago",
                          cancelamento_solicitado_em=INICIO)

    detalhe = cliente.get(f"/pedidos/{pedido.id}", headers=cabecalho_admin).json()
    recusado = cliente.patch(f"/pedidos/{pedido.id}/status", json={"status": "enviado"}, headers=cabecalho_admin)

    assert detalhe["permitidos"] == ["cancelado"]
    assert recusado.status_code == 409 and "aceite ou recuse" in recusado.json()["detail"]
    sessao.expire_all()
    gravado = sessao.get(Pedido, pedido.id)
    assert gravado.status == "pago" and gravado.cancelamento_solicitado_em is not None

    cliente.post(f"/pedidos/{pedido.id}/cancelamento/recusar", headers=cabecalho_admin)
    liberado = cliente.patch(f"/pedidos/{pedido.id}/status", json={"status": "enviado"}, headers=cabecalho_admin)
    assert liberado.status_code == 200


def test_ca25_recoroar_o_campeao_ou_o_interino_da_422(cliente, sessao, cabecalho_admin):
    campeao, outro = Lutador(nome_ringue="Campeão"), Lutador(nome_ringue="Outro")
    faccao = Faccao(nome="A", membros=[Lutador(nome_ringue="A1"), Lutador(nome_ringue="A2")])
    simples, duplas = Cinturao(nome="Principal", divisao="simples"), Cinturao(nome="Duplas", divisao="duplas")
    sessao.add_all([campeao, outro, faccao, simples, duplas])
    sessao.add(Reinado(cinturao=simples, inicio=INICIO, campeoes=[ReinadoLutador(lutador=campeao)]))
    sessao.add(Reinado(cinturao=duplas, faccao=faccao, inicio=INICIO,
                       campeoes=[ReinadoLutador(lutador=m) for m in faccao.membros]))
    sessao.commit()
    ids = (simples.id, duplas.id, campeao.id, outro.id, faccao.id)
    simples_id, duplas_id, campeao_id, outro_id, faccao_id = ids

    def coroar(cinturao, acao, corpo):
        return cliente.post(f"/cinturoes/{cinturao}/{acao}", json=corpo, headers=cabecalho_admin)

    de_novo = coroar(simples_id, "campeao", {"lutador_id": campeao_id})
    faccao_de_novo = coroar(duplas_id, "campeao", {"faccao_id": faccao_id})
    assert de_novo.status_code == 422 and de_novo.json()["erros"][0]["campo"] == "lutador_id"
    assert faccao_de_novo.status_code == 422 and faccao_de_novo.json()["erros"][0]["campo"] == "faccao_id"
    assert _reinados(sessao) == 2

    assert coroar(simples_id, "interino", {"lutador_id": outro_id}).status_code == 200
    assert coroar(simples_id, "interino", {"lutador_id": outro_id}).status_code == 422
    assert _reinados(sessao) == 3


def test_ca26_desativado_continua_na_luta_mas_nao_entra_em_outra(cliente, sessao, cabecalho_admin):
    aco, caos, corvo, peao = lutadores = [Lutador(nome_ringue=n) for n in ("Aço", "Caos", "Corvo", "Peão")]
    cinturao = Cinturao(nome="Principal", divisao="simples")
    evento = Evento(nome="Noite", data_hora=INICIO, local="Ginásio")
    sessao.add_all([*lutadores, cinturao, evento])
    sessao.add(Luta(evento=evento, ordem=1, tipo="simples", cinturao=cinturao,
                    participantes=[Participante(lutador=aco), Participante(lutador=caos)]))
    sessao.commit()
    aco.ativo = cinturao.ativo = False
    sessao.commit()
    a, c, v, p, belt, noite = aco.id, caos.id, corvo.id, peao.id, cinturao.id, evento.id
    antiga = {"tipo": "simples", "lutador_ids": [a, c], "cinturao_id": belt}
    nova = {"tipo": "simples", "lutador_ids": [v, p]}

    def salvar(lutas):
        return cliente.put(f"/eventos/{noite}/lutas", json={"lutas": lutas}, headers=cabecalho_admin)

    assert salvar([antiga, nova]).status_code == 200
    assert salvar([nova, antiga]).status_code == 200  # reordenar não é entrar em outra luta
    outra = salvar([nova, antiga, {"tipo": "simples", "lutador_ids": [a, p]}])
    assert outra.status_code == 422 and outra.json()["erros"][0]["campo"] == "lutas.2.lutador_ids"
    cinto = salvar([nova, antiga, {**nova, "lutador_ids": [c, p], "cinturao_id": belt}])
    assert cinto.status_code == 422 and cinto.json()["erros"][0]["campo"] == "lutas.2.cinturao_id"


def test_ca27_estoque_que_mudou_nao_e_sobrescrito(cliente, sessao, cabecalho_admin, criar_categoria, criar_produto):
    categoria = criar_categoria()
    produto = criar_produto(categoria, estoque=5)
    corpo = {"nome": "Camiseta", "preco": "49.90", "estoque": 3, "categoria_id": categoria.id}
    url = f"/produtos/{produto.id}"

    velho = cliente.put(url, json={**corpo, "estoque_lido": 3}, headers=cabecalho_admin)
    assert velho.status_code == 409 and "agora é 5" in velho.json()["detail"]
    sessao.expire_all()
    assert sessao.get(Produto, produto.id).estoque == 5

    atual = cliente.put(url, json={**corpo, "estoque_lido": 5}, headers=cabecalho_admin)
    assert atual.status_code == 200 and atual.json()["estoque"] == 3


def test_ca29_erros_de_validacao_em_portugues(cliente, cabecalho_admin):
    cinturao = cliente.post("/cinturoes", json={"nome": "Trio", "divisao": "trio"}, headers=cabecalho_admin)
    sem_fuso = cliente.post("/eventos", headers=cabecalho_admin,
                            json={"nome": "Noite", "data_hora": "2027-05-01T20:00:00", "local": "Ginásio"})
    data = cliente.post("/eventos", headers=cabecalho_admin,
                        json={"nome": "Noite", "data_hora": "ontem", "local": "Ginásio"})

    mensagens = [r.json()["erros"][0]["mensagem"] for r in (cinturao, sem_fuso, data)]
    assert mensagens[0] == "Valor inválido. Use 'simples' ou 'duplas'."
    assert "fuso" in mensagens[1] and "data e hora" in mensagens[2]


def test_ca30_administrador_nao_ve_solicitar_cancelamento(
    cliente, cabecalho_admin, criar_usuario, cabecalho_de, criar_categoria, criar_produto, criar_pedido,
):
    dono = criar_usuario("cliente", "dono@exemplo.com")
    pedido = criar_pedido(dono, [(criar_produto(criar_categoria()), 1)])

    visto_admin = cliente.get(f"/pedidos/{pedido.id}", headers=cabecalho_admin).json()
    visto_dono = cliente.get(f"/pedidos/{pedido.id}", headers=cabecalho_de(dono)).json()

    assert visto_admin["pode_solicitar_cancelamento"] is False
    assert visto_dono["pode_solicitar_cancelamento"] is True


def test_ca16_busca_por_nome_usa_o_indice(sessao):
    consulta = select(Produto.id).where(contem(Produto.nome, "camiseta"))
    compilada = consulta.compile(dialect=sessao.connection().dialect)
    # A tabela do teste é minúscula: sem isto o PostgreSQL prefere ler tudo.
    sessao.execute(text("SET LOCAL enable_seqscan = off"))
    linhas = sessao.connection().exec_driver_sql(f"EXPLAIN {compilada}", compilada.params)
    plano = "\n".join(linha for (linha,) in linhas)
    sessao.rollback()

    assert "ix_produto_nome_busca" in plano
