"""índice da busca por nome

A vitrine procura parte do nome, sem diferenciar maiúsculas nem acentos (LIKE '%termo%').
Um índice B-tree não atende busca no meio do texto: este é um GIN de trigramas (pg_trgm),
sobre a mesma expressão que a consulta usa.

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-05
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0007"
down_revision: Union[str, Sequence[str], None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Copiados da consulta (repositorios/produtos.py): a migration não depende do código da aplicação.
COM_ACENTO = "áàâãäÁÀÂÃÄéèêëÉÈÊËíìîïÍÌÎÏóòôõöÓÒÔÕÖúùûüÚÙÛÜçÇñÑ"
SEM_ACENTO = "aaaaaaaaaaeeeeeeeeiiiiiiiioooooooooouuuuuuuuccnn"


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.execute(
        "CREATE INDEX ix_produto_nome_busca ON produto "
        f"USING gin (lower(translate(nome, '{COM_ACENTO}', '{SEM_ACENTO}')) gin_trgm_ops)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX ix_produto_nome_busca")
