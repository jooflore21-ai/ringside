"""Categorias (docs/specs/002-admin-catalogo): regras de serviço e rotas."""

import pytest

from app.core.erros import Conflito, NaoEncontrado
from app.models import Categoria
from app.schemas.categoria import CategoriaEntrada
from app.servicos import categorias


# --- Serviço ----------------------------------------------------------------


def test_ca02_cria_categoria(sessao):
    categoria = categorias.criar(sessao, CategoriaEntrada(nome="  Camisetas  "))

    assert categoria.id
    assert categoria.nome == "Camisetas"
    assert categoria.ativo is True


def test_ca03_nome_repetido_mudando_maiusculas_e_conflito(sessao, criar_categoria):
    criar_categoria("Camisetas")

    with pytest.raises(Conflito):
        categorias.criar(sessao, CategoriaEntrada(nome="CAMISETAS"))


def test_ca03_renomear_para_nome_de_outra_e_conflito(sessao, criar_categoria):
    criar_categoria("Camisetas")
    outra = criar_categoria("Bonés")

    with pytest.raises(Conflito):
        categorias.atualizar(sessao, outra.id, CategoriaEntrada(nome="camisetas"))


def test_ca03_regravar_o_proprio_nome_com_outra_grafia_e_permitido(sessao, criar_categoria):
    categoria = criar_categoria("camisetas")

    editada = categorias.atualizar(sessao, categoria.id, CategoriaEntrada(nome="Camisetas"))

    assert editada.nome == "Camisetas"


def test_ca03_corrida_na_criacao_vira_conflito_e_nao_erro_do_banco(sessao, criar_categoria, monkeypatch):
    criar_categoria("Camisetas")
    # Simula a segunda requisição, que consultou antes de a primeira gravar.
    monkeypatch.setattr(categorias.categorias, "buscar_por_nome", lambda *_a, **_k: None)

    with pytest.raises(Conflito):
        categorias.criar(sessao, CategoriaEntrada(nome="Camisetas"))


def test_ca04_desativa_sem_apagar_e_reativa(sessao, criar_categoria):
    categoria = criar_categoria()

    categorias.desativar(sessao, categoria.id)
    assert sessao.get(Categoria, categoria.id).ativo is False

    categorias.atualizar(sessao, categoria.id, CategoriaEntrada(nome="Camisetas", ativo=True))
    assert sessao.get(Categoria, categoria.id).ativo is True


def test_ca04_categoria_com_produto_ativo_nao_desativa(sessao, criar_categoria, criar_produto):
    categoria = criar_categoria()
    criar_produto(categoria, ativo=True)

    with pytest.raises(Conflito):
        categorias.desativar(sessao, categoria.id)
    with pytest.raises(Conflito):
        categorias.atualizar(sessao, categoria.id, CategoriaEntrada(nome="Camisetas", ativo=False))
    assert sessao.get(Categoria, categoria.id).ativo is True


def test_ca04_categoria_so_com_produto_inativo_desativa(sessao, criar_categoria, criar_produto):
    categoria = criar_categoria()
    criar_produto(categoria, ativo=False)

    categorias.desativar(sessao, categoria.id)

    assert sessao.get(Categoria, categoria.id).ativo is False


def test_categoria_inexistente_e_nao_encontrada(sessao):
    with pytest.raises(NaoEncontrado):
        categorias.desativar(sessao, 999)
    with pytest.raises(NaoEncontrado):
        categorias.atualizar(sessao, 999, CategoriaEntrada(nome="Qualquer"))


# --- Rotas ------------------------------------------------------------------


def test_ca01_lista_publica_so_com_ativas_em_ordem_alfabetica(cliente, criar_categoria):
    criar_categoria("Pôsteres")
    criar_categoria("bonés")
    criar_categoria("Antigas", ativo=False)
    criar_categoria("Camisetas")

    resposta = cliente.get("/categorias")

    assert resposta.status_code == 200
    assert [c["nome"] for c in resposta.json()] == ["bonés", "Camisetas", "Pôsteres"]
    assert set(resposta.json()[0]) == {"id", "nome", "ativo"}


def test_ca02_admin_cria_e_edita_categoria(cliente, cabecalho_admin):
    criada = cliente.post("/categorias", json={"nome": " Camisetas "}, headers=cabecalho_admin)

    assert criada.status_code == 201
    assert criada.json()["nome"] == "Camisetas"
    assert criada.json()["ativo"] is True

    editada = cliente.put(
        f"/categorias/{criada.json()['id']}", json={"nome": "Camisas", "ativo": True}, headers=cabecalho_admin
    )

    assert editada.status_code == 200
    assert editada.json()["nome"] == "Camisas"


def test_ca03_nome_repetido_responde_409_e_nome_invalido_422(cliente, cabecalho_admin, criar_categoria):
    criar_categoria("Camisetas")

    repetido = cliente.post("/categorias", json={"nome": "camisetas"}, headers=cabecalho_admin)
    curto = cliente.post("/categorias", json={"nome": "a"}, headers=cabecalho_admin)
    so_espacos = cliente.post("/categorias", json={"nome": "    "}, headers=cabecalho_admin)
    longo = cliente.post("/categorias", json={"nome": "x" * 81}, headers=cabecalho_admin)
    extra = cliente.post("/categorias", json={"nome": "Boné", "id": 7}, headers=cabecalho_admin)

    assert repetido.status_code == 409
    assert repetido.headers["content-type"] == "application/problem+json"
    for resposta in (curto, so_espacos, longo, extra):
        assert resposta.status_code == 422
        assert resposta.json()["erros"][0]["campo"] in {"nome", "id"}


def test_ca04_desativar_some_da_lista_publica_e_fica_na_do_admin(cliente, cabecalho_admin, criar_categoria):
    categoria = criar_categoria("Camisetas")

    resposta = cliente.delete(f"/categorias/{categoria.id}", headers=cabecalho_admin)

    assert resposta.status_code == 204
    assert resposta.content == b""
    assert cliente.get("/categorias").json() == []
    todas = cliente.get("/admin/categorias", headers=cabecalho_admin).json()
    assert [(c["nome"], c["ativo"]) for c in todas] == [("Camisetas", False)]


def test_ca04_desativar_categoria_com_produto_ativo_responde_409(
    cliente, cabecalho_admin, criar_categoria, criar_produto
):
    categoria = criar_categoria()
    criar_produto(categoria)

    resposta = cliente.delete(f"/categorias/{categoria.id}", headers=cabecalho_admin)

    assert resposta.status_code == 409
    assert resposta.json()["detail"] == categorias.TEM_PRODUTOS_ATIVOS
    assert [c["nome"] for c in cliente.get("/categorias").json()] == ["Camisetas"]


def test_ca04_reativar_pelo_put(cliente, cabecalho_admin, criar_categoria):
    categoria = criar_categoria("Camisetas", ativo=False)

    resposta = cliente.put(
        f"/categorias/{categoria.id}", json={"nome": "Camisetas", "ativo": True}, headers=cabecalho_admin
    )

    assert resposta.status_code == 200
    assert [c["nome"] for c in cliente.get("/categorias").json()] == ["Camisetas"]


def test_categoria_inexistente_responde_404(cliente, cabecalho_admin):
    assert cliente.put("/categorias/999", json={"nome": "Boné"}, headers=cabecalho_admin).status_code == 404
    assert cliente.delete("/categorias/999", headers=cabecalho_admin).status_code == 404
    assert cliente.delete("/categorias/abc", headers=cabecalho_admin).status_code == 422


ROTAS_ADMIN = [
    ("post", "/categorias", {"nome": "Boné"}),
    ("put", "/categorias/1", {"nome": "Boné"}),
    ("delete", "/categorias/1", None),
    ("get", "/admin/categorias", None),
]


@pytest.mark.parametrize("metodo, caminho, corpo", ROTAS_ADMIN)
def test_ca10_sem_token_responde_401(cliente, criar_categoria, metodo, caminho, corpo):
    criar_categoria()

    resposta = getattr(cliente, metodo)(caminho, **({"json": corpo} if corpo else {}))

    assert resposta.status_code == 401


@pytest.mark.parametrize("metodo, caminho, corpo", ROTAS_ADMIN)
def test_ca10_cliente_responde_403_e_nada_muda(
    cliente, cabecalho_cliente, sessao, criar_categoria, metodo, caminho, corpo
):
    criar_categoria()

    resposta = getattr(cliente, metodo)(caminho, headers=cabecalho_cliente, **({"json": corpo} if corpo else {}))

    assert resposta.status_code == 403
    sessao.expire_all()
    assert [(c.nome, c.ativo) for c in sessao.query(Categoria)] == [("Camisetas", True)]


def test_nfr004_swagger_documenta_as_rotas_de_categorias(cliente):
    doc = cliente.get("/openapi.json").json()

    assert doc["components"]["schemas"]["CategoriaEntrada"]["examples"]
    assert doc["components"]["schemas"]["CategoriaSaida"]["examples"]
    assert doc["paths"]["/categorias"]["post"]["security"] == [{"HTTPBearer": []}]
    assert "security" not in doc["paths"]["/categorias"]["get"]
    for codigo in ("401", "403", "409", "422"):
        assert "application/problem+json" in doc["paths"]["/categorias"]["post"]["responses"][codigo]["content"]
