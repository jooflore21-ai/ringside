"""Regras dos produtos: categoria ativa, preço exato e desativação sem apagar registros."""

from sqlalchemy.orm import Session

from app.core.erros import Conflito, DadoInvalido, NaoEncontrado
from app.models import Categoria, Cinturao, Evento, Faccao, Lutador, Produto
from app.repositorios import categorias, produtos
from app.schemas.produto import ProdutoEntrada

NAO_ENCONTRADO = "Produto não encontrado."
CATEGORIA_INEXISTENTE = "Categoria não encontrada."
CATEGORIA_INATIVA = "A categoria está inativa. Reative-a ou escolha outra."
ESTOQUE_MUDOU = "O estoque mudou enquanto você editava: agora é {atual}. Confira e salve de novo."

# Campo do vínculo -> (o que ele aponta, mensagem quando não existe).
VINCULOS = {
    "evento_id": (Evento, "Evento não encontrado."),
    "lutador_id": (Lutador, "Lutador não encontrado."),
    "faccao_id": (Faccao, "Facção não encontrada."),
    "cinturao_id": (Cinturao, "Cinturão não encontrado."),
}


def listar(sessao: Session, *, pagina: int, tamanho: int) -> tuple[list[Produto], int]:
    return produtos.listar_pagina(sessao, pagina=pagina, tamanho=tamanho)


def obter(sessao: Session, produto_id: int) -> Produto:
    produto = produtos.buscar_por_id(sessao, produto_id)
    if produto is None:
        raise NaoEncontrado(NAO_ENCONTRADO)
    return produto


def _categoria(sessao: Session, categoria_id: int, *, exigir_ativa: bool) -> Categoria:
    categoria = categorias.buscar_por_id(sessao, categoria_id)
    if categoria is None:
        raise DadoInvalido("categoria_id", CATEGORIA_INEXISTENTE)
    if exigir_ativa and not categoria.ativo:
        raise Conflito(CATEGORIA_INATIVA)
    return categoria


def _vinculos(sessao: Session, dados: ProdutoEntrada) -> dict:
    """Só os vínculos enviados no corpo; cada um precisa apontar para um registro existente (RN-12)."""
    enviados = {}
    for campo, (modelo, mensagem) in VINCULOS.items():
        if campo not in dados.model_fields_set:
            continue
        valor = getattr(dados, campo)
        if valor is not None and sessao.get(modelo, valor) is None:
            raise DadoInvalido(campo, mensagem)
        enviados[campo] = valor
    return enviados


def criar(sessao: Session, dados: ProdutoEntrada) -> Produto:
    categoria = _categoria(sessao, dados.categoria_id, exigir_ativa=True)  # RN-06
    vinculos = _vinculos(sessao, dados)
    produto = produtos.criar(
        sessao, nome=dados.nome, descricao=dados.descricao, preco=dados.preco, estoque=dados.estoque,
        imagem_url=dados.imagem_url, ativo=dados.ativo, categoria=categoria,
    )
    for campo, valor in vinculos.items():
        setattr(produto, campo, valor)
    sessao.commit()
    return produto


def atualizar(sessao: Session, produto_id: int, dados: ProdutoEntrada) -> Produto:
    # Trava antes de ler: nenhuma venda entra entre a conferência do estoque e a gravação.
    estoque_atual = produtos.travar_estoque(sessao, produto_id)
    produto = obter(sessao, produto_id)
    if dados.estoque_lido is not None and dados.estoque_lido != estoque_atual:
        sessao.rollback()
        raise Conflito(ESTOQUE_MUDOU.format(atual=estoque_atual))
    # RN-06 e RN-10: ao mudar de categoria ou ao ficar ativo, a categoria precisa estar ativa.
    exigir_ativa = dados.ativo or dados.categoria_id != produto.categoria_id
    categoria = _categoria(sessao, dados.categoria_id, exigir_ativa=exigir_ativa)
    # Vínculo não enviado fica como está; enviado como nulo, é removido.
    for campo, valor in _vinculos(sessao, dados).items():
        setattr(produto, campo, valor)
    produto.nome = dados.nome
    produto.descricao = dados.descricao
    produto.preco = dados.preco
    produto.estoque = dados.estoque
    produto.imagem_url = dados.imagem_url
    produto.ativo = dados.ativo
    produto.categoria = categoria
    sessao.commit()
    return produto


def desativar(sessao: Session, produto_id: int) -> None:
    produto = obter(sessao, produto_id)
    if produto.ativo:
        produto.ativo = False
        sessao.commit()
