"""DTOs de evento e do card de lutas."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import AliasChoices, AwareDatetime, BaseModel, ConfigDict, Field

from app.schemas.comum import texto
from app.schemas.produto import CategoriaId, Descricao, ProdutoPublico
from app.schemas.tema_comum import CinturaoRef, LutadorRef

TipoLuta = Literal["simples", "duplas", "triple_threat"]
MAXIMO_DE_LUTAS = 15


class EventoEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "nome": "Noite do Ringside",
                    "data_hora": "2026-12-12T20:00:00-03:00",
                    "local": "Ginásio Municipal, Chapecó",
                    "descricao": None,
                    "ativo": True,
                }
            ]
        },
    )

    nome: texto(2, 150)
    data_hora: AwareDatetime  # sem fuso é recusado: o horário precisa ser inequívoco
    local: texto(2, 150)
    descricao: Descricao = None
    ativo: bool = True


class LutaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: TipoLuta
    # Simples e triple threat usam `lutador_ids`; duplas usa `times`. As quantidades são do serviço.
    lutador_ids: Annotated[list[CategoriaId], Field(max_length=10)] = []
    times: Annotated[list[Annotated[list[CategoriaId], Field(max_length=10)]], Field(max_length=4)] | None = None
    cinturao_id: CategoriaId | None = None


class CardEntrada(BaseModel):
    """O card inteiro, na ordem: a posição na lista é a ordem da luta. Lista vazia limpa o card."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{"lutas": [
                {"tipo": "simples", "lutador_ids": [1, 2], "cinturao_id": 1},
                {"tipo": "duplas", "times": [[2, 3], [4, 5]]},
            ]}]
        },
    )

    lutas: Annotated[list[LutaEntrada], Field(max_length=MAXIMO_DE_LUTAS)]


class ParticipanteSaida(LutadorRef):
    time: int | None


class LutaSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ordem: int
    tipo: str
    cinturao: CinturaoRef | None
    # No modelo, `Luta.elenco` traz os participantes já na ordem da tela.
    participantes: list[ParticipanteSaida] = Field(validation_alias=AliasChoices("elenco", "participantes"))


class EventoResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    data_hora: datetime
    local: str
    ativo: bool


class EventoDetalhe(EventoResumo):
    descricao: str | None
    lutas: list[LutaSaida]
    ingressos: list[ProdutoPublico]
