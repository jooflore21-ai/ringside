"""Acesso aos dados de categoria. Sem regra de negócio e sem commit: a transação é do serviço."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Categoria, Produto


def listar(sessao: Session, *, somente_ativas: bool) -> list[Categoria]:
    consulta = select(Categoria).order_by(func.lower(Categoria.nome), Categoria.id)
    if somente_ativas:
        consulta = consulta.where(Categoria.ativo.is_(True))
    return list(sessao.scalars(consulta))


def buscar_por_id(sessao: Session, categoria_id: int) -> Categoria | None:
    return sessao.get(Categoria, categoria_id)


def buscar_por_nome(sessao: Session, nome: str, *, ignorar_id: int | None = None) -> Categoria | None:
    """Procura sem diferenciar maiúsculas. `ignorar_id` serve para a edição não colidir consigo mesma."""
    consulta = select(Categoria).where(func.lower(Categoria.nome) == nome.lower())
    if ignorar_id is not None:
        consulta = consulta.where(Categoria.id != ignorar_id)
    return sessao.scalars(consulta).first()


def criar(sessao: Session, *, nome: str, ativo: bool) -> Categoria:
    categoria = Categoria(nome=nome, ativo=ativo)
    sessao.add(categoria)
    sessao.flush()  # envia o INSERT agora, para o UNIQUE do nome já ser conferido
    return categoria


def contar_produtos_ativos(sessao: Session, categoria_id: int) -> int:
    return sessao.scalar(
        select(func.count())
        .select_from(Produto)
        .where(Produto.categoria_id == categoria_id, Produto.ativo.is_(True))
    )
