"""times nas lutas de duplas

- participante.time: 1 ou 2 em luta de duplas; nulo nas demais.

As lutas de duplas já gravadas recebem os times agrupando os lutadores por facção:
ordenados por facção e id, os dois primeiros formam o time 1.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-04
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: Union[str, Sequence[str], None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("participante", sa.Column("time", sa.SmallInteger(), nullable=True))
    op.create_check_constraint("ck_participante_time", "participante", "time IN (1, 2)")
    op.execute(
        """
        UPDATE participante AS p
           SET time = CASE WHEN ordem.posicao <= 2 THEN 1 ELSE 2 END
          FROM (
                SELECT pa.luta_id, pa.lutador_id,
                       row_number() OVER (
                           PARTITION BY pa.luta_id ORDER BY l.faccao_id NULLS LAST, l.id
                       ) AS posicao
                  FROM participante pa
                  JOIN lutador l ON l.id = pa.lutador_id
                  JOIN luta ON luta.id = pa.luta_id
                 WHERE luta.tipo = 'duplas'
               ) AS ordem
         WHERE p.luta_id = ordem.luta_id AND p.lutador_id = ordem.lutador_id
        """
    )


def downgrade() -> None:
    op.drop_constraint("ck_participante_time", "participante", type_="check")
    op.drop_column("participante", "time")
