"""Peças de validação compartilhadas entre os schemas."""

from typing import Annotated

from fastapi import Path
from pydantic import AfterValidator, StringConstraints

# Maior valor de uma coluna INTEGER do PostgreSQL: acima disso a consulta viraria erro 500.
INT_MAXIMO = 2_147_483_647
# Identificador na URL: números fora da faixa do banco são 422, não erro interno.
IdNaUrl = Annotated[int, Path(ge=1, le=INT_MAXIMO)]


def sem_caractere_nulo(valor: str) -> str:
    # O PostgreSQL não aceita o caractere nulo em texto; sem isto viraria erro 500.
    if "\x00" in valor:
        raise ValueError("Há um caractere não permitido.")
    return valor


def texto(minimo: int, maximo: int):
    """Texto sem espaços nas pontas, com tamanho entre `minimo` e `maximo` caracteres."""
    return Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=minimo, max_length=maximo),
        AfterValidator(sem_caractere_nulo),
    ]
