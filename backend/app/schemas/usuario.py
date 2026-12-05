"""DTOs do perfil. O e-mail e o papel não são editáveis: `extra="forbid"` os recusa (422)."""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.auth import Nome, SenhaNova


class PerfilEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"nome": "Ana Souza Lima"}]})

    nome: Nome


class SenhaEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"senha_atual": "minha-senha-forte", "senha_nova": "outra-senha-forte"}]},
    )

    # Sem tamanho mínimo: a regra de 8 caracteres vale para a senha nova, não para conferir a atual.
    senha_atual: str = Field(min_length=1, max_length=72)
    senha_nova: SenhaNova
