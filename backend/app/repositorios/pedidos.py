"""Acesso aos dados de pedido. Sem regra de negócio e sem commit: a transação é do serviço."""

from decimal import Decimal

from sqlalchemy.orm import Session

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
