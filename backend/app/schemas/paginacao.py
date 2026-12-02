"""Paginação das listagens (NFR-005: no máximo 50 itens por resposta)."""

from typing import Annotated, Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel

T = TypeVar("T")

TAMANHO_PADRAO = 20
TAMANHO_MAXIMO = 50

Pagina_ = Annotated[int, Query(ge=1, le=1_000_000, description="Número da página, a partir de 1.")]
Tamanho = Annotated[
    int, Query(ge=1, le=TAMANHO_MAXIMO, description=f"Itens por página (até {TAMANHO_MAXIMO}).")
]


class Pagina(BaseModel, Generic[T]):
    itens: list[T]
    total: int
    pagina: int
    tamanho: int
