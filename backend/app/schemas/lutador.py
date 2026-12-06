"""DTOs de lutador."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.schemas.comum import texto
from app.schemas.produto import CategoriaId, Descricao, ImagemUrl, ProdutoPublico
from app.schemas.tema_comum import CinturaoRef, EventoRef, FaccaoRef, Titulo

Alinhamento = Literal["face", "heel"]


class LutadorEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "nome_ringue": "Corvo Negro",
                    "alinhamento": "heel",
                    "bio": "Ninguém sabe de onde ele veio.",
                    "foto_url": "https://exemplo.com/corvo.jpg",
                    "faccao_id": 1,
                    "ativo": True,
                }
            ]
        },
    )

    nome_ringue: texto(2, 100)
    alinhamento: Alinhamento
    bio: Descricao = None
    foto_url: ImagemUrl = None
    faccao_id: CategoriaId | None = None  # mesmo tipo de id: inteiro de verdade, positivo
    ativo: bool = True


class LutadorResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome_ringue: str
    alinhamento: str
    foto_url: str | None
    faccao: FaccaoRef | None
    ativo: bool


class LutaDoLutador(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    evento: EventoRef
    ordem: int
    tipo: str
    cinturao: CinturaoRef | None


class LutadorDetalhe(LutadorResumo):
    bio: str | None
    titulos: list[Titulo]
    lutas: list[LutaDoLutador]
    produtos: list[ProdutoPublico]
