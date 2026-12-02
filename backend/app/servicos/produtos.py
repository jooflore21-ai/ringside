"""Regras dos produtos: categoria ativa, preço exato e desativação sem apagar registros."""

from sqlalchemy.orm import Session

from app.core.erros import Conflito, DadoInvalido, NaoEncontrado
from app.models import Categoria, Produto
from app.repositorios import categorias, produtos
from app.schemas.produto import ProdutoEntrada

NAO_ENCONTRADO = "Produto não encontrado."
CATEGORIA_INEXISTENTE = "Categoria não encontrada."
CATEGORIA_INATIVA = "A categoria está inativa. Reative-a ou escolha outra."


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


def criar(sessao: Session, dados: ProdutoEntrada) -> Produto:
    categoria = _categoria(sessao, dados.categoria_id, exigir_ativa=True)  # RN-06
    produto = produtos.criar(
        sessao, nome=dados.nome, descricao=dados.descricao, preco=dados.preco, estoque=dados.estoque,
        imagem_url=dados.imagem_url, ativo=dados.ativo, categoria=categoria,
    )
    sessao.commit()
    return produto


def atualizar(sessao: Session, produto_id: int, dados: ProdutoEntrada) -> Produto:
    produto = obter(sessao, produto_id)
    # RN-06 e RN-10: ao mudar de categoria ou ao ficar ativo, a categoria precisa estar ativa.
    exigir_ativa = dados.ativo or dados.categoria_id != produto.categoria_id
    categoria = _categoria(sessao, dados.categoria_id, exigir_ativa=exigir_ativa)
    # Só os campos do formulário: evento, lutador, facção e cinturão não são tocados (RN-08).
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
