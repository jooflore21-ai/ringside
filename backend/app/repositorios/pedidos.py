"""Acesso aos dados de pedido. Sem regra de negócio e sem commit: a transação é do serviço."""

from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import ItemPedido, Pedido, Produto


def criar(
    sessao: Session, *, usuario_id: int, valor_total: Decimal, linhas: list[tuple[Produto, int, Decimal]],
) -> Pedido:
    """Cria o pedido e os itens `(produto, quantidade, preco_unitario)` na transação em curso."""
    pedido = Pedido(
        usuario_id=usuario_id,
        status="aguardando_pagamento",
        valor_total=valor_total,
        itens=[
            ItemPedido(produto=produto, quantidade=quantidade, preco_unitario=preco)
            for produto, quantidade, preco in linhas
        ],
    )
    sessao.add(pedido)
    sessao.flush()  # gera id e criado_em
    return pedido


def buscar_por_id(sessao: Session, pedido_id: int) -> Pedido | None:
    """Pedido com itens, produtos e cliente na mesma ida ao banco."""
    return sessao.scalar(
        select(Pedido)
        .options(
            selectinload(Pedido.itens).joinedload(ItemPedido.produto),
            joinedload(Pedido.usuario),
        )
        .where(Pedido.id == pedido_id)
    )


def travar(sessao: Session, pedido_id: int) -> Pedido | None:
    """Trava a linha do pedido até o fim da transação: duas decisões não se atropelam."""
    return sessao.scalar(select(Pedido).where(Pedido.id == pedido_id).with_for_update())


def travar_produtos(sessao: Session, ids: list[int]) -> dict[int, Produto]:
    """Trava os produtos em ordem de id (a mesma da compra, sem risco de deadlock)."""
    consulta = select(Produto).where(Produto.id.in_(ids)).order_by(Produto.id).with_for_update()
    return {p.id: p for p in sessao.scalars(consulta)}


def listar_pagina(
    sessao: Session, *, usuario_id: int | None = None, status: str | None = None,
    cancelamento_solicitado: bool | None = None, pagina: int, tamanho: int,
) -> tuple[list[tuple[Pedido, int]], int]:
    """Devolve ([(pedido, unidades)], total), do mais novo ao mais antigo."""
    filtros = []
    if usuario_id is not None:
        filtros.append(Pedido.usuario_id == usuario_id)
    if status is not None:
        filtros.append(Pedido.status == status)
    if cancelamento_solicitado is True:
        filtros.append(Pedido.cancelamento_solicitado_em.is_not(None))
    elif cancelamento_solicitado is False:
        filtros.append(Pedido.cancelamento_solicitado_em.is_(None))

    total = sessao.scalar(select(func.count()).select_from(Pedido).where(*filtros))
    unidades = (
        select(func.coalesce(func.sum(ItemPedido.quantidade), 0))
        .where(ItemPedido.pedido_id == Pedido.id)
        .scalar_subquery()
    )
    consulta = (
        select(Pedido, unidades)
        .options(joinedload(Pedido.usuario))
        .where(*filtros)
        .order_by(Pedido.criado_em.desc(), Pedido.id.desc())
        .offset((pagina - 1) * tamanho)
        .limit(tamanho)
    )
    return [(p, int(u)) for p, u in sessao.execute(consulta)], total
