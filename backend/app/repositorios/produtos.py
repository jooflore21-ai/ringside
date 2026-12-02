"""Acesso aos dados de produto. Sem regra de negócio e sem commit: a transação é do serviço."""

from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Categoria, Produto


def listar_pagina(sessao: Session, *, pagina: int, tamanho: int) -> tuple[list[Produto], int]:
    """Devolve (itens da página, total). A categoria vem na mesma consulta, sem uma por produto."""
    total = sessao.scalar(select(func.count()).select_from(Produto))
    consulta = (
        select(Produto)
        .options(joinedload(Produto.categoria))
        .order_by(func.lower(Produto.nome), Produto.id)
        .offset((pagina - 1) * tamanho)
        .limit(tamanho)
    )
    return list(sessao.scalars(consulta)), total


def buscar_por_id(sessao: Session, produto_id: int) -> Produto | None:
    return sessao.scalar(
        select(Produto).options(joinedload(Produto.categoria)).where(Produto.id == produto_id)
    )


def criar(
    sessao: Session, *, nome: str, descricao: str | None, preco: Decimal, estoque: int,
    imagem_url: str | None, ativo: bool, categoria: Categoria,
) -> Produto:
    produto = Produto(
        nome=nome, descricao=descricao, preco=preco, estoque=estoque,
        imagem_url=imagem_url, ativo=ativo, categoria=categoria,
    )
    sessao.add(produto)
    sessao.flush()  # gera id e criado_em
    return produto
