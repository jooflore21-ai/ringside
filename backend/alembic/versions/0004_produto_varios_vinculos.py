"""produto com vários vínculos

Um produto pode ligar-se, ao mesmo tempo, a um evento, um lutador, uma facção e um
cinturão (ex.: a caneca de um lutador em um show específico). Cai a regra que
permitia só um deles; as colunas continuam as mesmas.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-03
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0004"
down_revision: Union[str, Sequence[str], None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("ck_produto_um_vinculo", "produto", type_="check")


def downgrade() -> None:
    # Só passa se nenhum produto tiver mais de um vínculo.
    op.create_check_constraint(
        "ck_produto_um_vinculo", "produto",
        "num_nonnulls(evento_id, lutador_id, faccao_id, cinturao_id) <= 1",
    )
