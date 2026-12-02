"""Vitrine pública (docs/specs/003-vitrine): GET /produtos e GET /produtos/{id}."""

import pytest

from app.repositorios import produtos as repositorio


@pytest.fixture
def loja(criar_categoria, criar_produto):
    """Três categorias (uma inativa) e produtos de vários estados."""
    camisetas = criar_categoria("Camisetas")
    colecionaveis = criar_categoria("Colecionáveis")
    antigas = criar_categoria("Antigas", ativo=False)
    return {
        "camisetas": camisetas,
        "colecionaveis": colecionaveis,
        "antigas": antigas,
        "corvo": criar_produto(camisetas, "Camiseta Corvo Negro", preco="79.90", estoque=15),
        "gaucho": criar_produto(camisetas, "Camiseta Gaúcho de Aço", preco="79.90", estoque=0),
        "inativo": criar_produto(camisetas, "Camiseta Descontinuada", ativo=False),
        "caneca": criar_produto(colecionaveis, "Caneca Ringside", preco="39.90", estoque=30),
        "escondido": criar_produto(antigas, "Pôster Antigo"),
    }


def nomes(resposta) -> list[str]:
    return [p["nome"] for p in resposta.json()["itens"]]


def test_ca01_lista_so_produtos_ativos_de_categorias_ativas(cliente, loja):
    resposta = cliente.get("/produtos")

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert nomes(resposta) == ["Camiseta Corvo Negro", "Camiseta Gaúcho de Aço", "Caneca Ringside"]
    assert (corpo["total"], corpo["pagina"], corpo["tamanho"]) == (3, 1, 12)
    primeiro = corpo["itens"][0]
    assert set(primeiro) == {"id", "nome", "descricao", "preco", "estoque", "imagem_url", "categoria"}
    assert primeiro["preco"] == "79.90"
    assert primeiro["categoria"] == {"id": loja["camisetas"].id, "nome": "Camisetas"}


def test_rn07_esgotado_continua_na_lista_com_estoque_zero(cliente, loja):
    esgotado = next(p for p in cliente.get("/produtos").json()["itens"] if p["nome"].startswith("Camiseta Gaú"))

    assert esgotado["estoque"] == 0


def test_ca02_paginacao(cliente, criar_categoria, criar_produto):
    categoria = criar_categoria()
    for numero in range(1, 6):
        criar_produto(categoria, f"Produto {numero}")

    primeira = cliente.get("/produtos?pagina=1&tamanho=2")
    ultima = cliente.get("/produtos?pagina=3&tamanho=2")
    alem = cliente.get("/produtos?pagina=9&tamanho=2")

    assert nomes(primeira) == ["Produto 1", "Produto 2"]
    assert primeira.json()["total"] == 5
    assert nomes(ultima) == ["Produto 5"]
    assert alem.json()["itens"] == [] and alem.json()["total"] == 5


@pytest.mark.parametrize("consulta", ["tamanho=51", "tamanho=0", "pagina=0", "pagina=abc", "categoria=0",
                                      "categoria=99999999999", "busca=" + "x" * 101])
def test_ca02_parametros_fora_dos_limites_dao_422_no_campo(cliente, consulta):
    resposta = cliente.get(f"/produtos?{consulta}")

    assert resposta.status_code == 422
    assert resposta.headers["content-type"] == "application/problem+json"
    assert resposta.json()["erros"][0]["campo"] in {"tamanho", "pagina", "categoria", "busca"}


def test_nfr002_resposta_nunca_passa_de_50_itens(cliente, criar_categoria, criar_produto):
    categoria = criar_categoria()
    for numero in range(55):
        criar_produto(categoria, f"Produto {numero:02d}")

    corpo = cliente.get("/produtos?tamanho=50").json()

    assert len(corpo["itens"]) == 50
    assert corpo["total"] == 55


def test_ca03_busca_ignora_maiusculas_e_acha_em_qualquer_parte_do_nome(cliente, loja):
    minuscula = cliente.get("/produtos?busca=camiseta")
    maiuscula = cliente.get("/produtos?busca=CAMISETA")
    meio = cliente.get("/produtos?busca=ing")

    assert nomes(minuscula) == nomes(maiuscula) == ["Camiseta Corvo Negro", "Camiseta Gaúcho de Aço"]
    assert nomes(meio) == ["Caneca Ringside"]
    assert minuscula.json()["total"] == 2


def test_ca03_busca_em_branco_equivale_a_nao_buscar(cliente, loja):
    assert cliente.get("/produtos?busca=").json()["total"] == 3
    assert cliente.get("/produtos?busca=%20%20").json()["total"] == 3
    assert nomes(cliente.get("/produtos?busca=%20caneca%20")) == ["Caneca Ringside"]


@pytest.mark.parametrize("termo", ["gaucho", "GAUCHO", "gaúcho", "Gaúcho", "aco"])
def test_ca04_busca_ignora_acentos_nos_dois_lados(cliente, loja, termo):
    assert nomes(cliente.get("/produtos", params={"busca": termo})) == ["Camiseta Gaúcho de Aço"]


def test_ca04_acentuado_no_termo_acha_nome_sem_acento(cliente, criar_categoria, criar_produto):
    criar_produto(criar_categoria(), "Cafe Ringside")

    assert nomes(cliente.get("/produtos", params={"busca": "café"})) == ["Cafe Ringside"]


@pytest.mark.parametrize("termo", ["%", "_", "\\", "100%", "a_b"])
def test_ca04_curingas_do_sql_valem_como_texto(cliente, loja, termo):
    resposta = cliente.get("/produtos", params={"busca": termo})

    assert resposta.status_code == 200
    assert resposta.json()["itens"] == []


def test_ca04_nome_com_percentual_e_encontrado_literalmente(cliente, criar_categoria, criar_produto):
    criar_produto(criar_categoria(), "Combo 100% Ringside")
    criar_produto(criar_categoria("Outra"), "Combo 100 Ringside")

    assert nomes(cliente.get("/produtos", params={"busca": "100%"})) == ["Combo 100% Ringside"]


def test_ca04_caractere_nulo_na_busca_nao_vira_erro_500(cliente, loja):
    resposta = cliente.get("/produtos?busca=%00")

    assert resposta.status_code == 200
    assert resposta.json()["total"] == 3


def test_ca05_filtro_por_categoria_e_combinacao_com_busca(cliente, loja):
    so_categoria = cliente.get(f"/produtos?categoria={loja['colecionaveis'].id}")
    combinado = cliente.get(f"/produtos?categoria={loja['camisetas'].id}&busca=corvo")
    sem_resultado = cliente.get(f"/produtos?categoria={loja['colecionaveis'].id}&busca=corvo")

    assert nomes(so_categoria) == ["Caneca Ringside"]
    assert nomes(combinado) == ["Camiseta Corvo Negro"]
    assert sem_resultado.json()["itens"] == [] and sem_resultado.json()["total"] == 0


def test_ca05_categoria_inexistente_ou_inativa_devolve_lista_vazia(cliente, loja):
    for categoria_id in (999, loja["antigas"].id):
        resposta = cliente.get(f"/produtos?categoria={categoria_id}")

        assert resposta.status_code == 200
        assert resposta.json()["itens"] == [] and resposta.json()["total"] == 0


def test_rn01_produto_ativo_em_categoria_inativa_nao_aparece(cliente, loja):
    # O sistema impede esse estado (RN-10 da fase 2); a consulta protege mesmo assim.
    assert "Pôster Antigo" not in nomes(cliente.get("/produtos"))
    assert cliente.get(f"/produtos/{loja['escondido'].id}").status_code == 404


def test_ca06_detalhe_de_produto_ativo(cliente, loja):
    resposta = cliente.get(f"/produtos/{loja['corvo'].id}")

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["nome"] == "Camiseta Corvo Negro"
    assert corpo["preco"] == "79.90"
    assert corpo["estoque"] == 15
    assert corpo["categoria"]["nome"] == "Camisetas"
    assert set(corpo) == {"id", "nome", "descricao", "preco", "estoque", "imagem_url", "categoria"}


def test_ca07_inexistente_e_inativo_dao_404_mesmo_para_o_admin(cliente, loja, cabecalho_admin):
    for produto_id in (9999, loja["inativo"].id):
        anonimo = cliente.get(f"/produtos/{produto_id}")
        admin = cliente.get(f"/produtos/{produto_id}", headers=cabecalho_admin)

        assert anonimo.status_code == admin.status_code == 404
        assert anonimo.headers["content-type"] == "application/problem+json"


@pytest.mark.parametrize("produto_id", ["0", "99999999999", "abc"])
def test_ca07_id_fora_da_faixa_da_422(cliente, produto_id):
    assert cliente.get(f"/produtos/{produto_id}").status_code == 422


def test_ca13_mesma_resposta_para_visitante_cliente_e_administrador(
    cliente, loja, cabecalho_cliente, cabecalho_admin
):
    consulta = "/produtos?busca=camiseta"

    visitante = cliente.get(consulta).json()
    como_cliente = cliente.get(consulta, headers=cabecalho_cliente).json()
    como_admin = cliente.get(consulta, headers=cabecalho_admin).json()

    assert visitante == como_cliente == como_admin
    detalhe = f"/produtos/{loja['corvo'].id}"
    assert cliente.get(detalhe).json() == cliente.get(detalhe, headers=cabecalho_admin).json()


def test_escrita_no_mesmo_caminho_continua_exigindo_administrador(cliente, loja, cabecalho_cliente):
    caminho = f"/produtos/{loja['corvo'].id}"

    assert cliente.put(caminho, json={}).status_code == 401
    assert cliente.delete(caminho).status_code == 401
    assert cliente.delete(caminho, headers=cabecalho_cliente).status_code == 403
    assert cliente.get(caminho).status_code == 200


def test_nfr003_lista_usa_um_numero_fixo_de_consultas(cliente, criar_categoria, criar_produto):
    from sqlalchemy import event

    from app.db.sessao import engine

    categoria = criar_categoria()
    for numero in range(10):
        criar_produto(categoria, f"Produto {numero:02d}")
    consultas = []

    def contar(conexao, cursor, statement, *_):
        consultas.append(statement)

    event.listen(engine, "before_cursor_execute", contar)
    try:
        assert cliente.get("/produtos").status_code == 200
    finally:
        event.remove(engine, "before_cursor_execute", contar)

    # Uma para o total e uma para a página, não importa quantos produtos.
    assert len(consultas) == 2


def test_normalizar_tira_acento_e_maiuscula():
    assert repositorio.normalizar("Gaúcho de AÇO") == "gaucho de aco"


def test_nfr005_swagger_documenta_as_rotas_publicas(cliente):
    doc = cliente.get("/openapi.json").json()

    assert doc["components"]["schemas"]["ProdutoPublico"]["examples"]
    assert "security" not in doc["paths"]["/produtos"]["get"]
    assert "security" not in doc["paths"]["/produtos/{produto_id}"]["get"]
    assert "application/problem+json" in doc["paths"]["/produtos"]["get"]["responses"]["422"]["content"]
    assert "application/problem+json" in doc["paths"]["/produtos/{produto_id}"]["get"]["responses"]["404"]["content"]
