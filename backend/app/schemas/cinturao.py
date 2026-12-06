"""DTOs de cinturão e dos reinados."""

from datetime import datetime
from typing import Literal

from pydantic import AliasChoices, AwareDatetime, BaseModel, ConfigDict, Field

from app.schemas.comum import texto
from app.schemas.produto import CategoriaId, Descricao, ImagemUrl, ProdutoPublico
from app.schemas.tema_comum import FaccaoRef, LutadorRef

Divisao = Literal["simples", "duplas"]


class CinturaoEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "nome": "Cinturão Ringside",
                    "divisao": "simples",
                    "descricao": "O título principal da promoção.",
                    "imagem_url": None,
                    "ativo": True,
                }
            ]
        },
    )

    nome: texto(2, 100)
    divisao: Divisao
    descricao: Descricao = None
    imagem_url: ImagemUrl = None
    ativo: bool = True


class CoroacaoEntrada(BaseModel):
    """Simples: `lutador_id`. Duplas: `faccao_id`. `inicio` em branco = agora."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"lutador_id": 1}, {"faccao_id": 2, "inicio": "2026-11-20T22:00:00-03:00"}]},
    )

    lutador_id: CategoriaId | None = None  # mesmo tipo de id: inteiro de verdade, positivo
    faccao_id: CategoriaId | None = None
    inicio: AwareDatetime | None = None


class UnificacaoEntrada(BaseModel):
    """Quem venceu a luta entre o campeão e o interino."""

    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"vencedor": "interino"}]})

    vencedor: Literal["campeao", "interino"]


class ReinadoSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inicio: datetime
    fim: datetime | None
    interino: bool
    unificado_em: datetime | None
    # No modelo, os lutadores do reinado estão em `Reinado.lutadores`.
    campeoes: list[LutadorRef] = Field(validation_alias=AliasChoices("lutadores", "campeoes"))
    faccao: FaccaoRef | None


class CinturaoResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    divisao: str
    imagem_url: str | None
    campeao_atual: ReinadoSaida | None
    campeao_interino: ReinadoSaida | None
    ativo: bool


class CinturaoDetalhe(CinturaoResumo):
    descricao: str | None
    reinados: list[ReinadoSaida]
    produtos: list[ProdutoPublico]
