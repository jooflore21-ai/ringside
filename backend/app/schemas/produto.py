"""DTOs de produto. O preço é Decimal: vai e volta como texto no JSON, sem passar por float."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated
from urllib.parse import urlsplit

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    PlainSerializer,
    StringConstraints,
)

from app.schemas.categoria import CategoriaResumo
from app.schemas.comum import INT_MAXIMO, sem_caractere_nulo, texto

PRECO_MAXIMO = Decimal("99999999.99")


def _vazio_vira_none(valor):
    # Um campo opcional deixado em branco no formulário equivale a não informar.
    if isinstance(valor, str) and not valor.strip():
        return None
    return valor


def _url_http(valor: str) -> str:
    partes = urlsplit(valor)
    if partes.scheme not in ("http", "https") or not partes.netloc or any(c.isspace() for c in valor):
        raise ValueError("Informe um endereço que comece com http:// ou https://.")
    return valor


# O branco vira None antes de tudo; as regras de texto valem só quando há texto.
Descricao = Annotated[
    Annotated[
        str, StringConstraints(strip_whitespace=True, max_length=2000), AfterValidator(sem_caractere_nulo)
    ]
    | None,
    BeforeValidator(_vazio_vira_none),
]
ImagemUrl = Annotated[
    Annotated[str, StringConstraints(strip_whitespace=True, max_length=500), AfterValidator(_url_http)] | None,
    BeforeValidator(_vazio_vira_none),
]
Preco = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2, allow_inf_nan=False)]
# Sempre com duas casas ("79.90"), vindo da criação ou do banco.
PrecoSaida = Annotated[Decimal, PlainSerializer(lambda v: f"{v:.2f}", return_type=str, when_used="json")]
# strict: só número inteiro de verdade ("5" e 5.5 são recusados).
Estoque = Annotated[int, Field(strict=True, ge=0, le=INT_MAXIMO)]
CategoriaId = Annotated[int, Field(strict=True, ge=1, le=INT_MAXIMO)]


class ProdutoEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "nome": "Camiseta Ringside",
                    "descricao": "Algodão, estampa frontal.",
                    "preco": "79.90",
                    "estoque": 20,
                    "categoria_id": 1,
                    "imagem_url": "https://exemplo.com/camiseta.jpg",
                    "ativo": True,
                }
            ]
        },
    )

    nome: texto(2, 150)
    descricao: Descricao = None
    preco: Preco
    estoque: Estoque
    categoria_id: CategoriaId
    imagem_url: ImagemUrl = None
    ativo: bool = True
    # Na edição, o estoque que a tela leu: se mudou nesse meio tempo (venda, devolução), 409.
    estoque_lido: Estoque | None = None
    # Vínculos com o tema: opcionais e combináveis. Omitido na edição = fica como está.
    evento_id: CategoriaId | None = None
    lutador_id: CategoriaId | None = None
    faccao_id: CategoriaId | None = None
    cinturao_id: CategoriaId | None = None


class ProdutoSaida(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "nome": "Camiseta Ringside",
                    "descricao": "Algodão, estampa frontal.",
                    "preco": "79.90",
                    "estoque": 20,
                    "imagem_url": "https://exemplo.com/camiseta.jpg",
                    "ativo": True,
                    "criado_em": "2026-12-01T10:00:00-03:00",
                    "categoria": {"id": 1, "nome": "Camisetas"},
                    "evento_id": 1,
                    "lutador_id": 1,
                    "faccao_id": None,
                    "cinturao_id": None,
                }
            ]
        },
    )

    id: int
    nome: str
    descricao: str | None
    preco: PrecoSaida
    estoque: int
    imagem_url: str | None
    ativo: bool
    criado_em: datetime
    categoria: CategoriaResumo
    evento_id: int | None
    lutador_id: int | None
    faccao_id: int | None
    cinturao_id: int | None


class ProdutoPublico(BaseModel):
    """O produto como a vitrine mostra: sem `ativo` nem `criado_em`."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 7,
                    "nome": "Camiseta Corvo Negro",
                    "descricao": "Algodão, estampa frontal.",
                    "preco": "79.90",
                    "estoque": 15,
                    "imagem_url": None,
                    "categoria": {"id": 2, "nome": "Camisetas"},
                }
            ]
        },
    )

    id: int
    nome: str
    descricao: str | None
    preco: PrecoSaida
    estoque: int
    imagem_url: str | None
    categoria: CategoriaResumo
