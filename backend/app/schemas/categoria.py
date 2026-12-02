"""DTOs de categoria."""

from pydantic import BaseModel, ConfigDict

from app.schemas.comum import texto

NomeCategoria = texto(2, 80)


class CategoriaEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"nome": "Camisetas", "ativo": True}]},
    )

    nome: NomeCategoria
    ativo: bool = True


class CategoriaSaida(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={"examples": [{"id": 1, "nome": "Camisetas", "ativo": True}]},
    )

    id: int
    nome: str
    ativo: bool


class CategoriaResumo(BaseModel):
    """A categoria como aparece dentro de um produto."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
