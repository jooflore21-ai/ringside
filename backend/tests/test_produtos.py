"""Produtos (docs/specs/002-admin-catalogo): regras de serviço e rotas administrativas."""

from datetime import datetime, timezone
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.core.erros import Conflito, DadoInvalido, NaoEncontrado
from app.models import Evento, Produto
from app.schemas.produto import ProdutoEntrada
from app.servicos import produtos


def dados(categoria_id: int, **troca) -> dict:
    corpo = {"nome": "Camiseta Ringside", "preco": "79.90", "estoque": 20, "categoria_id": categoria_id}
    corpo.update(troca)
    return corpo


def entrada(categoria_id: int, **troca) -> ProdutoEntrada:
    return ProdutoEntrada(**dados(categoria_id, **troca))


def total_de_produtos(sessao) -> int:
    return sessao.scalar(select(func.count()).select_from(Produto))


# --- Serviço ----------------------------------------------------------------


def test_ca06_cria_produto_sem_perder_centavos(sessao, criar_categoria):
    categoria = criar_categoria()

    produto = produtos.criar(sessao, entrada(categoria.id, preco="0.10"))
    sessao.expire_all()

    gravado = sessao.get(Produto, produto.id)
    assert gravado.preco == Decimal("0.10")
    assert gravado.categoria.nome == "Camisetas"
    assert gravado.ativo is True


def test_ca07_categoria_inexistente_e_dado_invalido_no_campo(sessao):
    with pytest.raises(DadoInvalido) as erro:
        produtos.criar(sessao, entrada(999))

    assert erro.value.campo == "categoria_id"
    assert total_de_produtos(sessao) == 0


def test_ca07_categoria_inativa_e_conflito_ao_criar(sessao, criar_categoria):
    categoria = criar_categoria(ativo=False)

    with pytest.raises(Conflito):
        produtos.criar(sessao, entrada(categoria.id))
    assert total_de_produtos(sessao) == 0


def test_ca07_mover_para_categoria_inativa_e_conflito(sessao, criar_categoria, criar_produto):
    origem = criar_categoria("Camisetas")
    inativa = criar_categoria("Antigas", ativo=False)
    produto = criar_produto(origem)

    with pytest.raises(Conflito):
        produtos.atualizar(sessao, produto.id, entrada(inativa.id))
    assert sessao.get(Produto, produto.id).categoria_id == origem.id


def test_rn10_reativar_produto_em_categoria_inativa_e_conflito(sessao, criar_categoria, criar_produto):
    categoria = criar_categoria(ativo=False)
    produto = criar_produto(categoria, ativo=False)

    with pytest.raises(Conflito):
        produtos.atualizar(sessao, produto.id, entrada(categoria.id, ativo=True))


def test_rn10_editar_produto_inativo_em_categoria_inativa_e_permitido(sessao, criar_categoria, criar_produto):
    categoria = criar_categoria(ativo=False)
    produto = criar_produto(categoria, ativo=False)

    editado = produtos.atualizar(sessao, produto.id, entrada(categoria.id, ativo=False, estoque=3))

    assert editado.estoque == 3
    assert editado.ativo is False


def test_ca08_editar_preserva_o_vinculo_com_evento(sessao, criar_categoria, criar_produto):
    categoria = criar_categoria("Ingressos")
    evento = Evento(nome="Noite de Campeões", data_hora=datetime(2027, 1, 10, 20, tzinfo=timezone.utc), local="Arena")
    sessao.add(evento)
    sessao.commit()
    ingresso = criar_produto(categoria, nome="Ingresso pista", evento_id=evento.id)

    produtos.atualizar(sessao, ingresso.id, entrada(categoria.id, nome="Ingresso pista VIP", preco="250.00"))
    sessao.expire_all()

    gravado = sessao.get(Produto, ingresso.id)
    assert gravado.nome == "Ingresso pista VIP"
    assert gravado.evento_id == evento.id


def test_ca09_desativar_nao_apaga_e_reativar_volta(sessao, criar_categoria, criar_produto):
    produto = criar_produto(criar_categoria())

    produtos.desativar(sessao, produto.id)
    assert total_de_produtos(sessao) == 1
    assert sessao.get(Produto, produto.id).ativo is False

    produtos.atualizar(sessao, produto.id, entrada(produto.categoria_id, ativo=True))
    assert sessao.get(Produto, produto.id).ativo is True


def test_produto_inexistente_e_nao_encontrado(sessao, criar_categoria):
    categoria = criar_categoria()

    for chamada in (
        lambda: produtos.obter(sessao, 999),
        lambda: produtos.desativar(sessao, 999),
        lambda: produtos.atualizar(sessao, 999, entrada(categoria.id)),
    ):
        with pytest.raises(NaoEncontrado):
            chamada()


# --- Rotas ------------------------------------------------------------------


def test_ca06_admin_cria_produto_e_o_preco_volta_como_texto(cliente, cabecalho_admin, criar_categoria):
    categoria = criar_categoria()

    resposta = cliente.post(
        "/produtos",
        json=dados(categoria.id, nome="  Camiseta  ", descricao="Algodão", preco=79.9,
                   imagem_url="https://exemplo.com/a.jpg"),
        headers=cabecalho_admin,
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["nome"] == "Camiseta"
    assert corpo["preco"] == "79.90"
    assert corpo["estoque"] == 20
    assert corpo["ativo"] is True
    assert corpo["categoria"] == {"id": categoria.id, "nome": "Camisetas"}
    assert set(corpo) == {
        "id", "nome", "descricao", "preco", "estoque", "imagem_url", "ativo", "criado_em", "categoria",
        "evento_id", "lutador_id", "faccao_id", "cinturao_id",  # vínculos (fase 6)
    }


def test_ca06_edita_produto_pelo_put(cliente, cabecalho_admin, criar_categoria, criar_produto):
    categoria = criar_categoria()
    produto = criar_produto(categoria)

    resposta = cliente.put(
        f"/produtos/{produto.id}", json=dados(categoria.id, preco="0.30", estoque=0), headers=cabecalho_admin
    )

    assert resposta.status_code == 200
    assert resposta.json()["preco"] == "0.30"
    assert resposta.json()["estoque"] == 0


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("nome", "a"),
        ("nome", "x" * 151),
        ("nome", "   "),
        ("descricao", "x" * 2001),
        ("preco", "0"),
        ("preco", "-1"),
        ("preco", "10.999"),
        ("preco", "100000000.00"),
        ("preco", "abc"),
        ("preco", "NaN"),
        ("preco", None),
        ("estoque", -1),
        ("estoque", 1.5),
        ("estoque", "5"),
        ("estoque", True),
        ("estoque", 2**31),
        ("imagem_url", "ftp://exemplo.com/a.jpg"),
        ("imagem_url", "exemplo.com/a.jpg"),
        ("imagem_url", "https://exemplo.com/a b.jpg"),
        ("imagem_url", "https://" + "a" * 500 + ".com"),
        ("categoria_id", 0),
        ("categoria_id", "1"),
        ("categoria_id", 2**31),
        ("ativo", "talvez"),
    ],
)
def test_ca07_valor_fora_das_regras_responde_422_no_campo(
    cliente, cabecalho_admin, sessao, criar_categoria, campo, valor
):
    categoria = criar_categoria()
    corpo = dados(categoria.id)
    corpo[campo] = valor

    resposta = cliente.post("/produtos", json=corpo, headers=cabecalho_admin)

    assert resposta.status_code == 422
    erros = resposta.json()["erros"]
    assert [e["campo"] for e in erros] == [campo]
    assert erros[0]["mensagem"]
    assert total_de_produtos(sessao) == 0


def test_ca07_campo_obrigatorio_e_campo_desconhecido(cliente, cabecalho_admin, criar_categoria):
    categoria = criar_categoria()
    corpo = dados(categoria.id, destaque=True)
    del corpo["preco"]

    resposta = cliente.post("/produtos", json=corpo, headers=cabecalho_admin)

    assert resposta.status_code == 422
    assert {e["campo"] for e in resposta.json()["erros"]} == {"preco", "destaque"}


def test_ca07_opcionais_em_branco_viram_nulos(cliente, cabecalho_admin, criar_categoria):
    categoria = criar_categoria()

    resposta = cliente.post(
        "/produtos", json=dados(categoria.id, descricao="  ", imagem_url=""), headers=cabecalho_admin
    )

    assert resposta.status_code == 201
    assert resposta.json()["descricao"] is None
    assert resposta.json()["imagem_url"] is None


def test_ca07_categoria_inexistente_422_e_inativa_409(cliente, cabecalho_admin, criar_categoria):
    inativa = criar_categoria(ativo=False)

    inexistente = cliente.post("/produtos", json=dados(999), headers=cabecalho_admin)
    desativada = cliente.post("/produtos", json=dados(inativa.id), headers=cabecalho_admin)

    assert inexistente.status_code == 422
    assert inexistente.json()["erros"][0]["campo"] == "categoria_id"
    assert inexistente.headers["content-type"] == "application/problem+json"
    assert desativada.status_code == 409


def test_ca09_delete_desativa_sem_apagar_e_put_reativa(
    cliente, cabecalho_admin, sessao, criar_categoria, criar_produto
):
    categoria = criar_categoria()
    produto = criar_produto(categoria)

    resposta = cliente.delete(f"/produtos/{produto.id}", headers=cabecalho_admin)

    assert resposta.status_code == 204
    assert resposta.content == b""
    assert total_de_produtos(sessao) == 1
    assert cliente.get(f"/admin/produtos/{produto.id}", headers=cabecalho_admin).json()["ativo"] is False

    reativado = cliente.put(f"/produtos/{produto.id}", json=dados(categoria.id), headers=cabecalho_admin)
    assert reativado.json()["ativo"] is True


def test_ca05_admin_lista_produtos_inclusive_inativos_com_paginacao(
    cliente, cabecalho_admin, criar_categoria, criar_produto
):
    categoria = criar_categoria()
    for numero in range(1, 6):
        criar_produto(categoria, nome=f"Produto {numero}", ativo=numero != 3)

    primeira = cliente.get("/admin/produtos?pagina=1&tamanho=2", headers=cabecalho_admin).json()
    ultima = cliente.get("/admin/produtos?pagina=3&tamanho=2", headers=cabecalho_admin).json()
    alem = cliente.get("/admin/produtos?pagina=9&tamanho=2", headers=cabecalho_admin).json()

    assert (primeira["total"], primeira["pagina"], primeira["tamanho"]) == (5, 1, 2)
    assert [p["nome"] for p in primeira["itens"]] == ["Produto 1", "Produto 2"]
    assert [p["nome"] for p in ultima["itens"]] == ["Produto 5"]
    assert alem["itens"] == [] and alem["total"] == 5
    todos = cliente.get("/admin/produtos", headers=cabecalho_admin).json()
    assert [p["ativo"] for p in todos["itens"]] == [True, True, False, True, True]
    assert todos["tamanho"] == 20


@pytest.mark.parametrize("consulta", ["pagina=0", "pagina=abc", "tamanho=0", "tamanho=51", "tamanho=-1"])
def test_nfr005_paginacao_fora_dos_limites_responde_422(cliente, cabecalho_admin, consulta):
    resposta = cliente.get(f"/admin/produtos?{consulta}", headers=cabecalho_admin)

    assert resposta.status_code == 422
    assert resposta.json()["erros"][0]["campo"] in {"pagina", "tamanho"}


def test_nfr005_resposta_nunca_passa_de_50_itens(cliente, cabecalho_admin, criar_categoria, criar_produto):
    categoria = criar_categoria()
    for numero in range(55):
        criar_produto(categoria, nome=f"Produto {numero:02d}")

    corpo = cliente.get("/admin/produtos?tamanho=50", headers=cabecalho_admin).json()

    assert len(corpo["itens"]) == 50
    assert corpo["total"] == 55


def test_admin_produto_inexistente_ou_id_absurdo(cliente, cabecalho_admin):
    assert cliente.get("/admin/produtos/999", headers=cabecalho_admin).status_code == 404
    assert cliente.put("/produtos/999", json=dados(1), headers=cabecalho_admin).status_code == 404
    assert cliente.delete("/produtos/999", headers=cabecalho_admin).status_code == 404
    assert cliente.get("/admin/produtos/99999999999", headers=cabecalho_admin).status_code == 422
    assert cliente.delete("/produtos/0", headers=cabecalho_admin).status_code == 422


ROTAS_ADMIN = [
    ("post", "/produtos", True),
    ("put", "/produtos/1", True),
    ("delete", "/produtos/1", False),
    ("get", "/admin/produtos", False),
    ("get", "/admin/produtos/1", False),
]


def _chamar(cliente, metodo, caminho, com_corpo, categoria_id, **extra):
    argumentos = {"json": dados(categoria_id, nome="Alterado")} if com_corpo else {}
    return getattr(cliente, metodo)(caminho, **argumentos, **extra)


@pytest.mark.parametrize("metodo, caminho, com_corpo", ROTAS_ADMIN)
def test_ca10_sem_token_responde_401(cliente, criar_categoria, criar_produto, metodo, caminho, com_corpo):
    categoria = criar_categoria()
    criar_produto(categoria)

    assert _chamar(cliente, metodo, caminho, com_corpo, categoria.id).status_code == 401


@pytest.mark.parametrize("metodo, caminho, com_corpo", ROTAS_ADMIN)
def test_ca10_cliente_responde_403_e_nada_muda(
    cliente, cabecalho_cliente, sessao, criar_categoria, criar_produto, metodo, caminho, com_corpo
):
    categoria = criar_categoria()
    criar_produto(categoria)

    resposta = _chamar(cliente, metodo, caminho, com_corpo, categoria.id, headers=cabecalho_cliente)

    assert resposta.status_code == 403
    sessao.expire_all()
    assert [(p.nome, p.ativo) for p in sessao.query(Produto)] == [("Camiseta", True)]


def test_nfr004_swagger_documenta_as_rotas_de_produtos(cliente):
    doc = cliente.get("/openapi.json").json()

    assert doc["components"]["schemas"]["ProdutoEntrada"]["examples"]
    assert doc["components"]["schemas"]["ProdutoSaida"]["examples"]
    for caminho, metodo in [("/produtos", "post"), ("/admin/produtos", "get")]:
        assert doc["paths"][caminho][metodo]["security"] == [{"HTTPBearer": []}]
    for codigo in ("401", "403", "409", "422"):
        assert "application/problem+json" in doc["paths"]["/produtos"]["post"]["responses"][codigo]["content"]
