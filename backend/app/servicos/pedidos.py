"""Fechamento de pedido: tudo ou nada, com preço e total calculados no servidor."""

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.erros import Conflito, DadoInvalido, EstoqueInsuficiente, NaoEncontrado, SemPermissao, TransicaoInvalida
from app.models import Pedido, Usuario
from app.repositorios import pedidos, produtos
from app.schemas.pedido import ClienteResumo, PedidoDetalhe, PedidoEntrada, PedidoResumo, PedidoSaida
from app.schemas.produto import PRECO_MAXIMO

NAO_ATENDIDO = "Alguns itens não puderam ser atendidos. Nenhum pedido foi criado."
VALOR_ACIMA_DO_LIMITE = "O valor do pedido ultrapassa o limite permitido."


def _problema(item, produto, motivo: str, disponivel: int) -> dict:
    return {
        "produto_id": item.produto_id,
        "nome": produto.nome if produto else None,
        "motivo": motivo,
        "solicitado": item.quantidade,
        "disponivel": disponivel,
    }


def fechar(sessao: Session, usuario: Usuario, dados: PedidoEntrada) -> Pedido:
    try:
        return _fechar(sessao, usuario, dados)
    except BaseException:
        # Qualquer falha desfaz tudo, inclusive a baixa de estoque já feita em memória.
        sessao.rollback()
        raise


def _fechar(sessao: Session, usuario: Usuario, dados: PedidoEntrada) -> Pedido:
    # Trava as linhas: até o commit, ninguém mais lê nem muda o estoque destes produtos.
    travados = produtos.travar_para_compra(sessao, sorted({i.produto_id for i in dados.itens}))

    problemas = []
    for item in dados.itens:
        achado = travados.get(item.produto_id)
        if achado is None:
            problemas.append(_problema(item, None, "indisponivel", 0))
            continue
        produto, categoria_ativa = achado
        if not produto.ativo or not categoria_ativa:
            problemas.append(_problema(item, produto, "indisponivel", 0))
        elif produto.estoque < item.quantidade:
            problemas.append(_problema(item, produto, "estoque_insuficiente", produto.estoque))
    if problemas:
        raise EstoqueInsuficiente(NAO_ATENDIDO, problemas)

    # Preço lido sob a trava: é o do mesmo instante da baixa, e o que o cliente enviou não conta.
    linhas = [(travados[i.produto_id][0], i.quantidade, travados[i.produto_id][0].preco) for i in dados.itens]
    total = sum((preco * quantidade for _, quantidade, preco in linhas), Decimal("0"))
    if total > PRECO_MAXIMO:
        raise DadoInvalido("itens", VALOR_ACIMA_DO_LIMITE)

    for produto, quantidade, _ in linhas:
        produto.estoque -= quantidade
    pedido = pedidos.criar(sessao, usuario_id=usuario.id, valor_total=total, linhas=linhas)
    sessao.commit()
    return pedido


# --- Leitura e gestão (fase 5) ------------------------------------------------

NAO_ENCONTRADO = "Pedido não encontrado."
DE_OUTRA_CONTA = "Este pedido pertence a outra conta."
SEM_PENDENCIA = "Este pedido não tem solicitação de cancelamento pendente."
JA_SOLICITADO = "O cancelamento deste pedido já foi solicitado."
NAO_SE_CANCELA = "Este pedido não pode mais ser cancelado."
AGUARDA_DECISAO = "O cliente solicitou o cancelamento: aceite ou recuse antes de avançar."

# Ciclo do pedido (RN-01). Estados finais: entregue e cancelado.
TRANSICOES: dict[str, list[str]] = {
    "aguardando_pagamento": ["pago", "cancelado"],
    "pago": ["enviado", "cancelado"],
    "enviado": ["entregue", "cancelado"],
    "entregue": [],
    "cancelado": [],
}
# Só quem ainda pode virar "cancelado" pode ter o cancelamento solicitado.
PODEM_SOLICITAR = tuple(s for s, proximos in TRANSICOES.items() if "cancelado" in proximos)


def _permitidos(pedido: Pedido) -> list[str]:
    """Com cancelamento pendente, o único destino é aceitar (ou recusar a solicitação antes)."""
    proximos = TRANSICOES[pedido.status]
    if pedido.cancelamento_solicitado_em is None:
        return proximos
    return [s for s in proximos if s == "cancelado"]


def _detalhe(pedido: Pedido, *, admin: bool) -> PedidoDetalhe:
    base = PedidoSaida.de(pedido).model_dump()
    return PedidoDetalhe(
        **base,
        cancelamento_solicitado=pedido.cancelamento_solicitado_em is not None,
        pode_solicitar_cancelamento=(
            # Só o cliente solicita; quem vê como administrador é recusado pela rota.
            not admin and pedido.status in PODEM_SOLICITAR and pedido.cancelamento_solicitado_em is None
        ),
        cliente=ClienteResumo.model_validate(pedido.usuario) if admin else None,
        permitidos=_permitidos(pedido) if admin else None,
    )


def _resumo(pedido: Pedido, unidades: int, *, com_cliente: bool) -> PedidoResumo:
    return PedidoResumo(
        id=pedido.id, status=pedido.status, valor_total=pedido.valor_total, criado_em=pedido.criado_em,
        cancelamento_solicitado=pedido.cancelamento_solicitado_em is not None, quantidade_itens=unidades,
        cliente=ClienteResumo.model_validate(pedido.usuario) if com_cliente else None,
    )


def listar_meus(sessao: Session, usuario: Usuario, *, pagina: int, tamanho: int):
    linhas, total = pedidos.listar_pagina(sessao, usuario_id=usuario.id, pagina=pagina, tamanho=tamanho)
    return [_resumo(p, u, com_cliente=False) for p, u in linhas], total


def listar_todos(
    sessao: Session, *, status: str | None, cancelamento_solicitado: bool | None, pagina: int, tamanho: int,
):
    linhas, total = pedidos.listar_pagina(
        sessao, status=status, cancelamento_solicitado=cancelamento_solicitado, pagina=pagina, tamanho=tamanho,
    )
    return [_resumo(p, u, com_cliente=True) for p, u in linhas], total


def _do_usuario(pedido: Pedido | None, usuario: Usuario) -> Pedido:
    """404 se não existe; 403 se existe e é de outra conta (o administrador vê todos)."""
    if pedido is None:
        raise NaoEncontrado(NAO_ENCONTRADO)
    if usuario.papel != "admin" and pedido.usuario_id != usuario.id:
        raise SemPermissao(DE_OUTRA_CONTA)
    return pedido


def obter(sessao: Session, usuario: Usuario, pedido_id: int) -> PedidoDetalhe:
    pedido = _do_usuario(pedidos.buscar_por_id(sessao, pedido_id), usuario)
    return _detalhe(pedido, admin=usuario.papel == "admin")


def _confirmar(sessao: Session, pedido_id: int, *, admin: bool) -> PedidoDetalhe:
    """Relê o pedido já gravado (com itens e cliente) e monta a resposta."""
    sessao.expire_all()
    return _detalhe(pedidos.buscar_por_id(sessao, pedido_id), admin=admin)


def mudar_status(sessao: Session, pedido_id: int, novo: str) -> PedidoDetalhe:
    try:
        # A trava vem antes da conferência: o segundo administrador espera e vê o estado novo.
        pedido = pedidos.travar(sessao, pedido_id)
        if pedido is None:
            raise NaoEncontrado(NAO_ENCONTRADO)
        permitidos = _permitidos(pedido)
        if novo not in permitidos:
            detalhe = (
                AGUARDA_DECISAO if novo in TRANSICOES[pedido.status]
                else f"Não é possível passar de «{pedido.status}» para «{novo}»."
            )
            raise TransicaoInvalida(detalhe, pedido.status, permitidos)
        if novo == "cancelado":
            _devolver_estoque(sessao, pedido)
        pedido.status = novo
        pedido.cancelamento_solicitado_em = None
        sessao.commit()
    except BaseException:
        sessao.rollback()
        raise
    return _confirmar(sessao, pedido_id, admin=True)


def _devolver_estoque(sessao: Session, pedido: Pedido) -> None:
    """Soma de volta a quantidade de cada item; produto desativado também recebe."""
    quantidades = {i.produto_id: i.quantidade for i in pedido.itens}
    for produto_id, produto in pedidos.travar_produtos(sessao, sorted(quantidades)).items():
        produto.estoque += quantidades[produto_id]


def solicitar_cancelamento(sessao: Session, usuario: Usuario, pedido_id: int) -> PedidoDetalhe:
    try:
        pedido = _do_usuario(pedidos.travar(sessao, pedido_id), usuario)
        if pedido.cancelamento_solicitado_em is not None:
            raise Conflito(JA_SOLICITADO)
        if pedido.status not in PODEM_SOLICITAR:
            raise Conflito(NAO_SE_CANCELA)
        pedido.cancelamento_solicitado_em = datetime.now(timezone.utc)
        sessao.commit()
    except BaseException:
        sessao.rollback()
        raise
    return _confirmar(sessao, pedido_id, admin=False)


def recusar_cancelamento(sessao: Session, pedido_id: int) -> PedidoDetalhe:
    try:
        pedido = pedidos.travar(sessao, pedido_id)
        if pedido is None:
            raise NaoEncontrado(NAO_ENCONTRADO)
        if pedido.cancelamento_solicitado_em is None:
            raise Conflito(SEM_PENDENCIA)
        pedido.cancelamento_solicitado_em = None
        sessao.commit()
    except BaseException:
        sessao.rollback()
        raise
    return _confirmar(sessao, pedido_id, admin=True)
