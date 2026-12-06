"""Consultas iguais para as entidades do tema. Sem regra de negócio e sem commit."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session


def listar_pagina(
    sessao: Session, modelo, *, filtros: list, ordem: tuple, opcoes: tuple = (), pagina: int, tamanho: int,
) -> tuple[list, int]:
    total = sessao.scalar(select(func.count()).select_from(modelo).where(*filtros))
    consulta = (
        select(modelo)
        .options(*opcoes)
        .where(*filtros)
        .order_by(*ordem)
        .offset((pagina - 1) * tamanho)
        .limit(tamanho)
    )
    return list(sessao.scalars(consulta)), total


def existe_nome(sessao: Session, modelo, coluna, nome: str, *, ignorar_id: int | None = None) -> bool:
    """Procura sem diferenciar maiúsculas. `ignorar_id`: a edição não colide consigo mesma."""
    consulta = select(modelo.id).where(func.lower(coluna) == func.lower(nome))
    if ignorar_id is not None:
        consulta = consulta.where(modelo.id != ignorar_id)
    return sessao.scalar(consulta.limit(1)) is not None
