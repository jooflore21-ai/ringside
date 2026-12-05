"""cancelamento solicitado

O cliente solicita o cancelamento de um pedido; o administrador decide.
A solicitação é uma marca no pedido (e não um sexto status), para manter o
ciclo de status do enunciado.

- pedido.cancelamento_solicitado_em: quando o cliente pediu; nulo = sem pedido pendente.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-02
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: Union[str, Sequence[str], None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("pedido", sa.Column("cancelamento_solicitado_em", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("pedido", "cancelamento_solicitado_em")
