"""DTOs de entrada e saída da autenticação."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints

SENHA_MINIMO = 8
# O bcrypt só considera os primeiros 72 bytes: o que passar disso seria ignorado.
SENHA_MAXIMO = 72


def _sem_caractere_nulo(valor: str) -> str:
    # O PostgreSQL não aceita o caractere nulo em texto; sem isto viraria erro 500.
    if "\x00" in valor:
        raise ValueError("Há um caractere não permitido.")
    return valor


def _cabe_no_bcrypt(senha: str) -> str:
    # 72 caracteres acentuados ocupam mais de 72 bytes.
    if len(senha.encode()) > SENHA_MAXIMO:
        raise ValueError("Senha longa demais: o limite é de 72 bytes, e letras acentuadas ocupam 2.")
    return senha


Nome = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=2, max_length=120),
    AfterValidator(_sem_caractere_nulo),
]
# Minúsculas para "Ana@x.com" e "ana@x.com" serem a mesma conta.
EmailNovo = Annotated[EmailStr, AfterValidator(str.lower)]
# No login o formato não é validado: o EmailStr recusa domínios como ".local",
# usado pelo administrador do seed. Aqui o e-mail só é comparado.
EmailLogin = Annotated[
    str,
    StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=254),
    AfterValidator(_sem_caractere_nulo),
]


class RegistroEntrada(BaseModel):
    # extra="forbid": quem tentar enviar "papel" recebe 422. O cadastro sempre cria cliente.
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{"nome": "Ana Souza", "email": "ana@exemplo.com", "senha": "minha-senha-forte"}]
        },
    )

    nome: Nome
    email: EmailNovo
    senha: Annotated[
        str,
        Field(min_length=SENHA_MINIMO, max_length=SENHA_MAXIMO),
        AfterValidator(_cabe_no_bcrypt),
        AfterValidator(_sem_caractere_nulo),
    ]


class LoginEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"email": "ana@exemplo.com", "senha": "minha-senha-forte"}]},
    )

    email: EmailLogin
    # Sem tamanho mínimo: a regra de 8 caracteres vale para criar a senha, não para conferi-la.
    senha: Annotated[
        str,
        Field(min_length=1, max_length=SENHA_MAXIMO),
        AfterValidator(_cabe_no_bcrypt),
        AfterValidator(_sem_caractere_nulo),
    ]


class UsuarioSaida(BaseModel):
    """O que a API mostra de um usuário. O senha_hash não existe aqui."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 2,
                    "nome": "Ana Souza",
                    "email": "ana@exemplo.com",
                    "papel": "cliente",
                    "criado_em": "2026-11-29T14:30:00-03:00",
                }
            ]
        },
    )

    id: int
    nome: str
    email: str
    papel: Literal["cliente", "admin"]
    criado_em: datetime


class TokenSaida(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    usuario: UsuarioSaida
