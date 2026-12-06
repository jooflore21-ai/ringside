"""Acesso aos dados de cinturão e reinados. Sem regra de negócio e sem commit."""

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Cinturao, Reinado, ReinadoLutador
from app.repositorios import comum

# Reinados, campeões e facção carregados de uma vez, sem uma consulta por item.
_COM_REINADOS = (
    selectinload(Cinturao.reinados).selectinload(Reinado.campeoes).joinedload(ReinadoLutador.lutador),
    selectinload(Cinturao.reinados).joinedload(Reinado.faccao),
)


def listar_pagina(
    sessao: Session, *, somente_ativos: bool, pagina: int, tamanho: int,
) -> tuple[list[Cinturao], int]:
    filtros = [Cinturao.ativo.is_(True)] if somente_ativos else []
    return comum.listar_pagina(
        sessao, Cinturao, filtros=filtros, ordem=(func.lower(Cinturao.nome), Cinturao.id),
        opcoes=_COM_REINADOS, pagina=pagina, tamanho=tamanho,
    )


def buscar_por_id(sessao: Session, cinturao_id: int) -> Cinturao | None:
    return sessao.scalar(
        select(Cinturao)
        .options(*_COM_REINADOS)
        .where(Cinturao.id == cinturao_id)
        .execution_options(populate_existing=True)
    )


def travar(sessao: Session, cinturao_id: int) -> Cinturao | None:
    """Trava a linha do cinturão até o fim da transação: uma troca de campeão por vez."""
    return sessao.scalar(
        select(Cinturao)
        .where(Cinturao.id == cinturao_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )


def _em_aberto(sessao: Session, cinturao_id: int, condicao) -> Reinado | None:
    return sessao.scalar(
        select(Reinado).where(Reinado.cinturao_id == cinturao_id, Reinado.fim.is_(None), condicao)
    )


def reinado_atual(sessao: Session, cinturao_id: int) -> Reinado | None:
    """O reinado indiscutível em aberto."""
    return _em_aberto(sessao, cinturao_id, or_(Reinado.interino.is_(False), Reinado.unificado_em.is_not(None)))


def reinado_interino(sessao: Session, cinturao_id: int) -> Reinado | None:
    return _em_aberto(sessao, cinturao_id, and_(Reinado.interino.is_(True), Reinado.unificado_em.is_(None)))


def ultimo_fim(sessao: Session, cinturao_id: int, *, interinos: bool = False):
    """Fim mais recente entre os reinados (ou só entre os interinatos que não viraram indiscutíveis)."""
    consulta = select(func.max(Reinado.fim)).where(Reinado.cinturao_id == cinturao_id)
    if interinos:
        consulta = consulta.where(Reinado.interino.is_(True), Reinado.unificado_em.is_(None))
    return sessao.scalar(consulta)


def teve_campeao(sessao: Session, cinturao_id: int) -> bool:
    return sessao.scalar(select(Reinado.id).where(Reinado.cinturao_id == cinturao_id).limit(1)) is not None
