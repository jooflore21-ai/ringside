"""Acesso aos dados de produto. Sem regra de negócio e sem commit: a transação é do serviço."""

from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, contains_eager, joinedload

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


# --- Vitrine (pública) -------------------------------------------------------

_COM_ACENTO = "áàâãäÁÀÂÃÄéèêëÉÈÊËíìîïÍÌÎÏóòôõöÓÒÔÕÖúùûüÚÙÛÜçÇñÑ"
_SEM_ACENTO = "aaaaaaaaaaeeeeeeeeiiiiiiiioooooooooouuuuuuuuccnn"
assert len(_COM_ACENTO) == len(_SEM_ACENTO)
_TABELA = str.maketrans(_COM_ACENTO, _SEM_ACENTO)


def normalizar(texto: str) -> str:
    """Minúsculas e sem acento: 'Gaúcho' vira 'gaucho'. Mesma regra aplicada ao nome no SQL."""
    return texto.translate(_TABELA).lower()


def _curinga_literal(texto: str) -> str:
    # %, _ e \ digitados pela pessoa valem como texto, nunca como curinga do LIKE.
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _visiveis():
    """Produto ativo, de categoria ativa. O JOIN já traz a categoria, sem uma consulta por produto."""
    return (Produto.ativo.is_(True), Categoria.ativo.is_(True))


def listar_vitrine(
    sessao: Session, *, busca: str | None, categoria_id: int | None, pagina: int, tamanho: int,
) -> tuple[list[Produto], int]:
    filtros = list(_visiveis())
    if busca:
        nome = func.lower(func.translate(Produto.nome, _COM_ACENTO, _SEM_ACENTO))
        filtros.append(nome.like(f"%{_curinga_literal(normalizar(busca))}%", escape="\\"))
    if categoria_id is not None:
        filtros.append(Produto.categoria_id == categoria_id)

    total = sessao.scalar(select(func.count()).select_from(Produto).join(Produto.categoria).where(*filtros))
    consulta = (
        select(Produto)
        .join(Produto.categoria)
        .options(contains_eager(Produto.categoria))
        .where(*filtros)
        .order_by(func.lower(Produto.nome), Produto.id)
        .offset((pagina - 1) * tamanho)
        .limit(tamanho)
    )
    return list(sessao.scalars(consulta)), total


def buscar_visivel(sessao: Session, produto_id: int) -> Produto | None:
    return sessao.scalar(
        select(Produto)
        .join(Produto.categoria)
        .options(contains_eager(Produto.categoria))
        .where(Produto.id == produto_id, *_visiveis())
    )


# --- Compra -------------------------------------------------------------------


def travar_para_compra(sessao: Session, ids: list[int]) -> dict[int, tuple[Produto, bool]]:
    """Trava as linhas dos produtos até o fim da transação. Devolve {id: (produto, categoria_ativa)}.

    A ordem por id é sempre a mesma: dois pedidos que cruzam os mesmos produtos esperam
    um pelo outro em fila, em vez de travar um ao outro (deadlock).
    """
    consulta = (
        select(Produto, Categoria.ativo)
        .join(Produto.categoria)
        .where(Produto.id.in_(ids))
        .order_by(Produto.id)
        .with_for_update(of=Produto)
    )
    return {produto.id: (produto, categoria_ativa) for produto, categoria_ativa in sessao.execute(consulta)}
