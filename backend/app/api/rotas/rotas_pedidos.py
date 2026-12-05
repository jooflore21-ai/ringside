"""Pedidos. As rotas só traduzem HTTP; as regras estão em servicos/pedidos.py."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencias import ClienteAtual, SessaoBanco, UsuarioAtual, exige_admin
from app.core.erros import exemplo_problema
from app.schemas.comum import IdNaUrl
from app.schemas.paginacao import Pagina, Pagina_, Tamanho
from app.schemas.pedido import STATUS, PedidoDetalhe, PedidoEntrada, PedidoResumo, PedidoSaida, StatusEntrada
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
        403: exemplo_problema(403, "sem-permissao", "Acesso negado", "Apenas clientes podem fazer isto.",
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


TAMANHO_LISTA = 10
SEM_TOKEN = "Envie o token no cabeçalho Authorization: Bearer."
NAO_ADMIN = "Apenas administradores podem acessar este recurso."

_401 = exemplo_problema(401, "nao-autenticado", "Autenticação necessária", SEM_TOKEN, "/pedidos")
_403_ADMIN = exemplo_problema(403, "sem-permissao", "Acesso negado", NAO_ADMIN, "/pedidos")
_404 = exemplo_problema(404, "nao-encontrado", "Recurso não encontrado", pedidos.NAO_ENCONTRADO, "/pedidos/999")
_422 = exemplo_problema(
    422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.", "/pedidos",
    erros=[{"campo": "status", "mensagem": "Valor inválido."}],
)

Filtro = Annotated[STATUS | None, Query(description="Só pedidos com este status.")]
Pendente = Annotated[
    bool | None, Query(description="`true`: só pedidos com cancelamento solicitado; `false`: só os sem.")
]


# `/meus` vem antes de `/{pedido_id}`: o FastAPI casa as rotas na ordem em que são declaradas.
@router.get(
    "/meus",
    response_model=Pagina[PedidoResumo],
    summary="Histórico dos próprios pedidos, do mais novo ao mais antigo",
    responses={401: _401, 422: _422},
)
def meus(sessao: SessaoBanco, usuario: UsuarioAtual, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_LISTA) -> dict:
    itens, total = pedidos.listar_meus(sessao, usuario, pagina=pagina, tamanho=tamanho)
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "",
    response_model=Pagina[PedidoResumo],
    dependencies=[Depends(exige_admin)],
    summary="Todos os pedidos, com o cliente de cada um (administrador)",
    responses={401: _401, 403: _403_ADMIN, 422: _422},
)
def listar(
    sessao: SessaoBanco, status: Filtro = None, cancelamento_solicitado: Pendente = None,
    pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_LISTA,
) -> dict:
    itens, total = pedidos.listar_todos(
        sessao, status=status, cancelamento_solicitado=cancelamento_solicitado, pagina=pagina, tamanho=tamanho,
    )
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/{pedido_id}",
    response_model=PedidoDetalhe,
    summary="Pedido completo: do dono ou do administrador",
    responses={
        401: _401,
        403: exemplo_problema(403, "sem-permissao", "Acesso negado", pedidos.DE_OUTRA_CONTA, "/pedidos/7"),
        404: _404,
        422: _422,
    },
)
def detalhe(pedido_id: IdNaUrl, sessao: SessaoBanco, usuario: UsuarioAtual) -> PedidoDetalhe:
    return pedidos.obter(sessao, usuario, pedido_id)


@router.patch(
    "/{pedido_id}/status",
    response_model=PedidoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Muda o status do pedido (administrador). Cancelar devolve o estoque",
    responses={
        401: _401,
        403: _403_ADMIN,
        404: _404,
        409: exemplo_problema(
            409, "transicao-invalida", "Transição de status inválida",
            "Não é possível passar de «entregue» para «cancelado».", "/pedidos/7/status",
            status_atual="entregue", permitidos=[],
        ),
        422: _422,
    },
)
def mudar_status(pedido_id: IdNaUrl, dados: StatusEntrada, sessao: SessaoBanco) -> PedidoDetalhe:
    return pedidos.mudar_status(sessao, pedido_id, dados.status)


@router.post(
    "/{pedido_id}/cancelamento",
    response_model=PedidoDetalhe,
    summary="O cliente solicita o cancelamento do próprio pedido (o administrador decide)",
    responses={
        401: _401,
        403: exemplo_problema(403, "sem-permissao", "Acesso negado", pedidos.DE_OUTRA_CONTA, "/pedidos/7/cancelamento"),
        404: _404,
        409: exemplo_problema(409, "conflito", "Conflito com o estado atual", pedidos.JA_SOLICITADO,
                              "/pedidos/7/cancelamento"),
    },
)
def solicitar_cancelamento(pedido_id: IdNaUrl, sessao: SessaoBanco, cliente: ClienteAtual) -> PedidoDetalhe:
    return pedidos.solicitar_cancelamento(sessao, cliente, pedido_id)


@router.post(
    "/{pedido_id}/cancelamento/recusar",
    response_model=PedidoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Recusa a solicitação de cancelamento (administrador); o pedido segue como estava",
    responses={
        401: _401,
        403: _403_ADMIN,
        404: _404,
        409: exemplo_problema(409, "conflito", "Conflito com o estado atual", pedidos.SEM_PENDENCIA,
                              "/pedidos/7/cancelamento/recusar"),
    },
)
def recusar_cancelamento(pedido_id: IdNaUrl, sessao: SessaoBanco) -> PedidoDetalhe:
    return pedidos.recusar_cancelamento(sessao, pedido_id)
