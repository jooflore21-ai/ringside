"""DTOs de facção."""

from pydantic import BaseModel, ConfigDict

from app.schemas.comum import texto
from app.schemas.produto import Descricao, ImagemUrl, ProdutoPublico
from app.schemas.tema_comum import LutadorRef, Titulo


class FaccaoEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "nome": "Bando do Corvo",
                    "descricao": "Chegam juntos, batem juntos, fogem juntos.",
                    "logo_url": None,
                    "ativo": True,
                }
            ]
        },
    )

    nome: texto(2, 100)
    descricao: Descricao = None
    logo_url: ImagemUrl = None
    ativo: bool = True


class FaccaoResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    logo_url: str | None
    total_membros: int
    ativo: bool


class FaccaoDetalhe(FaccaoResumo):
    descricao: str | None
    membros: list[LutadorRef]
    titulos: list[Titulo]
    produtos: list[ProdutoPublico]
