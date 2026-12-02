"""Pedidos. As rotas só traduzem HTTP; as regras estão em servicos/pedidos.py."""

from fastapi import APIRouter, status

from app.api.dependencias import ClienteAtual, SessaoBanco
from app.core.erros import exemplo_problema
from app.schemas.pedido import PedidoEntrada, PedidoSaida
from app.servicos import pedidos

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


@router.post(
    "",
    response_model=PedidoSaida,
    status_code=status.HTTP_201_CREATED,
    summary="Fecha um pedido a partir dos itens do carrinho (cliente)",
    description=(
        "Cria o pedido, grava os itens com o preço atual e dá baixa no estoque, tudo em uma única "
        "transação. Preço e total são calculados no servidor. Se algum item não puder ser atendido, "
        "nada é gravado e a resposta 409 lista cada item com problema."
    ),
    responses={
        401: exemplo_problema(401, "nao-autenticado", "Autenticação necessária",
                              "Envie o token no cabeçalho Authorization: Bearer.", "/pedidos"),
        403: exemplo_problema(403, "sem-permissao", "Acesso negado", "Apenas clientes podem fechar pedidos.",
                              "/pedidos"),
        409: exemplo_problema(
            409, "estoque-insuficiente", "Estoque insuficiente", pedidos.NAO_ATENDIDO, "/pedidos",
            itens=[
                {"produto_id": 1, "nome": "Ringside — Noite do Ringside", "motivo": "estoque_insuficiente",
                 "solicitado": 3, "disponivel": 2},
                {"produto_id": 99, "nome": None, "motivo": "indisponivel", "solicitado": 1, "disponivel": 0},
            ],
        ),
        422: exemplo_problema(
            422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.", "/pedidos",
            erros=[{"campo": "itens.0.quantidade", "mensagem": "Deve ser maior ou igual a 1."}],
        ),
    },
)
def fechar(dados: PedidoEntrada, sessao: SessaoBanco, cliente: ClienteAtual) -> PedidoSaida:
    return PedidoSaida.de(pedidos.fechar(sessao, cliente, dados))
