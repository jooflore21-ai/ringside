"""Acesso aos dados de facção. Sem regra de negócio e sem commit: a transação é do serviço."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Faccao, Reinado
from app.repositorios import comum


def listar_pagina(
    sessao: Session, *, somente_ativas: bool, pagina: int, tamanho: int,
) -> tuple[list[Faccao], int]:
    filtros = [Faccao.ativo.is_(True)] if somente_ativas else []
    return comum.listar_pagina(
        sessao, Faccao, filtros=filtros, ordem=(func.lower(Faccao.nome), Faccao.id),
        opcoes=(selectinload(Faccao.membros),), pagina=pagina, tamanho=tamanho,
    )


def buscar_por_id(sessao: Session, faccao_id: int) -> Faccao | None:
    return sessao.scalar(
        select(Faccao).options(selectinload(Faccao.membros)).where(Faccao.id == faccao_id)
    )


def titulos(sessao: Session, faccao_id: int) -> list[Reinado]:
    consulta = (
        select(Reinado)
        .options(joinedload(Reinado.cinturao))
        .where(Reinado.faccao_id == faccao_id)
        .order_by(Reinado.inicio.desc(), Reinado.id.desc())
    )
    return list(sessao.scalars(consulta))
