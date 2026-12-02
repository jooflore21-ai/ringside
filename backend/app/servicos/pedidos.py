"""Fechamento de pedido: tudo ou nada, com preço e total calculados no servidor."""

from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.erros import DadoInvalido, EstoqueInsuficiente
from app.models import Pedido, Usuario
from app.repositorios import pedidos, produtos
from app.schemas.pedido import PedidoEntrada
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
