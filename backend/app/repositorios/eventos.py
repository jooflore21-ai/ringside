"""Acesso aos dados de evento e do card. Sem regra de negócio e sem commit."""

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Evento, Luta, Participante
from app.repositorios import comum

_COM_CARD = (
    selectinload(Evento.lutas).selectinload(Luta.participantes).joinedload(Participante.lutador),
    selectinload(Evento.lutas).joinedload(Luta.cinturao),
)


def listar_publicos(
    sessao: Session, *, proximos: bool, agora: datetime, pagina: int, tamanho: int,
) -> tuple[list[Evento], int]:
    if proximos:
        filtro, ordem = Evento.data_hora >= agora, (Evento.data_hora, Evento.id)
    else:
        filtro, ordem = Evento.data_hora < agora, (Evento.data_hora.desc(), Evento.id.desc())
    return comum.listar_pagina(
        sessao, Evento, filtros=[Evento.ativo.is_(True), filtro], ordem=ordem,
        pagina=pagina, tamanho=tamanho,
    )


def listar_todos(sessao: Session, *, pagina: int, tamanho: int) -> tuple[list[Evento], int]:
    return comum.listar_pagina(
        sessao, Evento, filtros=[], ordem=(Evento.data_hora.desc(), Evento.id.desc()),
        pagina=pagina, tamanho=tamanho,
    )


def buscar_por_id(sessao: Session, evento_id: int) -> Evento | None:
    return sessao.scalar(
        select(Evento)
        .options(*_COM_CARD)
        .where(Evento.id == evento_id)
        .execution_options(populate_existing=True)
    )


def travar(sessao: Session, evento_id: int) -> Evento | None:
    """Trava o evento até o fim da transação: um card gravado por vez."""
    return sessao.scalar(select(Evento).where(Evento.id == evento_id).with_for_update())


def apagar_card(sessao: Session, evento_id: int) -> None:
    # Os participantes saem junto (ON DELETE CASCADE).
    sessao.execute(delete(Luta).where(Luta.evento_id == evento_id))
