"""campeão interino

Um cinturão passa a ter, ao mesmo tempo, no máximo um campeão indiscutível e um interino.

- reinado.interino: o reinado começou como interino.
- reinado.unificado_em: quando o interino passou a campeão indiscutível; nulo = não passou.

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-04
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: Union[str, Sequence[str], None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

INDISCUTIVEL = "fim IS NULL AND (NOT interino OR unificado_em IS NOT NULL)"
INTERINO = "fim IS NULL AND interino AND unificado_em IS NULL"


def upgrade() -> None:
    op.add_column(
        "reinado", sa.Column("interino", sa.Boolean(), nullable=False, server_default=sa.false())
    )
    op.add_column("reinado", sa.Column("unificado_em", sa.DateTime(timezone=True), nullable=True))
    op.drop_index("uq_reinado_atual_por_cinturao", table_name="reinado")
    op.create_index(
        "uq_reinado_atual_por_cinturao", "reinado", ["cinturao_id"], unique=True,
        postgresql_where=sa.text(INDISCUTIVEL),
    )
    op.create_index(
        "uq_reinado_interino_por_cinturao", "reinado", ["cinturao_id"], unique=True,
        postgresql_where=sa.text(INTERINO),
    )


def downgrade() -> None:
    # Só passa se nenhum cinturão tiver dois reinados em aberto.
    op.drop_index("uq_reinado_interino_por_cinturao", table_name="reinado")
    op.drop_index("uq_reinado_atual_por_cinturao", table_name="reinado")
    op.create_index(
        "uq_reinado_atual_por_cinturao", "reinado", ["cinturao_id"], unique=True,
        postgresql_where=sa.text("fim IS NULL"),
    )
    op.drop_column("reinado", "unificado_em")
    op.drop_column("reinado", "interino")
