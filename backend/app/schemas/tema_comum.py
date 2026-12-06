"""Referências curtas entre as entidades do tema.

`ativo` vai junto para a tela saber se mostra o nome com link ou só o nome:
quem foi desativado continua no histórico, mas não tem mais página pública (RN-02).
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class _Referencia(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ativo: bool


class LutadorRef(_Referencia):
    nome_ringue: str


class FaccaoRef(_Referencia):
    nome: str


class CinturaoRef(_Referencia):
    nome: str
    divisao: str


class EventoRef(_Referencia):
    nome: str
    data_hora: datetime


class Titulo(BaseModel):
    """Um reinado visto por quem o teve. `fim` nulo = é o campeão atual."""

    model_config = ConfigDict(from_attributes=True)

    cinturao: CinturaoRef
    inicio: datetime
    fim: datetime | None
    interino: bool
    unificado_em: datetime | None
