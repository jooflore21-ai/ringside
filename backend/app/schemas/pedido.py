"""DTOs de pedido. Preço, total, status e usuário nunca vêm do cliente: só produto e quantidade."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import Pedido
from app.schemas.comum import INT_MAXIMO
from app.schemas.produto import PrecoSaida

MAXIMO_ITENS = 50

ProdutoId = Annotated[int, Field(strict=True, ge=1, le=INT_MAXIMO)]
Quantidade = Annotated[int, Field(strict=True, ge=1, le=INT_MAXIMO)]


class ItemEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    produto_id: ProdutoId
    quantidade: Quantidade


class PedidoEntrada(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"itens": [{"produto_id": 1, "quantidade": 2}, {"produto_id": 7, "quantidade": 1}]}]},
    )

    itens: Annotated[list[ItemEntrada], Field(min_length=1, max_length=MAXIMO_ITENS)]

    @field_validator("itens")
    @classmethod
    def _sem_repetidos(cls, itens: list[ItemEntrada]) -> list[ItemEntrada]:
        ids = [i.produto_id for i in itens]
        if len(ids) != len(set(ids)):
            raise ValueError("Cada produto deve aparecer uma só vez; some as quantidades.")
        return itens


class ItemPedidoSaida(BaseModel):
    produto_id: int
    nome: str
    quantidade: int
    preco_unitario: PrecoSaida
    subtotal: PrecoSaida


class PedidoSaida(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 12,
                    "status": "aguardando_pagamento",
                    "valor_total": "169.70",
                    "criado_em": "2026-12-02T15:30:00-03:00",
                    "itens": [
                        {"produto_id": 7, "nome": "Camiseta Corvo Negro", "quantidade": 2,
                         "preco_unitario": "79.90", "subtotal": "159.80"},
                        {"produto_id": 3, "nome": "Caneca Ringside", "quantidade": 1,
                         "preco_unitario": "9.90", "subtotal": "9.90"},
                    ],
                }
            ]
        },
    )

    id: int
    status: str
    valor_total: PrecoSaida
    criado_em: datetime
    itens: list[ItemPedidoSaida]

    @classmethod
    def de(cls, pedido: Pedido) -> "PedidoSaida":
        return cls(
            id=pedido.id,
            status=pedido.status,
            valor_total=pedido.valor_total,
            criado_em=pedido.criado_em,
            itens=[
                ItemPedidoSaida(
                    produto_id=i.produto_id, nome=i.produto.nome, quantidade=i.quantidade,
                    preco_unitario=i.preco_unitario, subtotal=i.preco_unitario * i.quantidade,
                )
                for i in pedido.itens
            ],
        )


# --- Leitura e gestão (fase 5) ------------------------------------------------

STATUS = Literal["aguardando_pagamento", "pago", "enviado", "entregue", "cancelado"]


class ClienteResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: str


class PedidoResumo(BaseModel):
    """Linha das listas. `cliente` só aparece na lista do administrador."""

    id: int
    status: STATUS
    valor_total: PrecoSaida
    criado_em: datetime
    cancelamento_solicitado: bool
    quantidade_itens: int
    cliente: ClienteResumo | None = None


class PedidoDetalhe(PedidoSaida):
    """Pedido completo. `cliente` e `permitidos` só vão para o administrador."""

    status: STATUS
    cancelamento_solicitado: bool
    pode_solicitar_cancelamento: bool
    cliente: ClienteResumo | None = None
    permitidos: list[STATUS] | None = None


class StatusEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"status": "pago"}]})

    status: STATUS
