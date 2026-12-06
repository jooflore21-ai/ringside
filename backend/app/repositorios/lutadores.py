"""Acesso aos dados de lutador. Sem regra de negócio e sem commit: a transação é do serviço."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session, contains_eager, joinedload

from app.models import Evento, Luta, Lutador, Participante, Reinado, ReinadoLutador
from app.repositorios import comum
from app.repositorios.produtos import contem


def listar_pagina(
    sessao: Session, *, somente_ativos: bool, busca: str | None, alinhamento: str | None,
    faccao_id: int | None, pagina: int, tamanho: int,
) -> tuple[list[Lutador], int]:
    filtros = []
    if somente_ativos:
        filtros.append(Lutador.ativo.is_(True))
    if busca:
        filtros.append(contem(Lutador.nome_ringue, busca))
    if alinhamento:
        filtros.append(Lutador.alinhamento == alinhamento)
    if faccao_id is not None:
        filtros.append(Lutador.faccao_id == faccao_id)
    return comum.listar_pagina(
        sessao, Lutador, filtros=filtros, ordem=(func.lower(Lutador.nome_ringue), Lutador.id),
        opcoes=(joinedload(Lutador.faccao),), pagina=pagina, tamanho=tamanho,
    )


def buscar_por_id(sessao: Session, lutador_id: int) -> Lutador | None:
    return sessao.scalar(
        select(Lutador).options(joinedload(Lutador.faccao)).where(Lutador.id == lutador_id)
    )


def titulos(sessao: Session, lutador_id: int) -> list[Reinado]:
    consulta = (
        select(Reinado)
        .join(Reinado.campeoes)
        .options(joinedload(Reinado.cinturao))
        .where(ReinadoLutador.lutador_id == lutador_id)
        .order_by(Reinado.inicio.desc(), Reinado.id.desc())
    )
    return list(sessao.scalars(consulta))


def lutas(sessao: Session, lutador_id: int) -> list[Luta]:
    consulta = (
        select(Luta)
        .join(Luta.evento)
        .join(Luta.participantes)
        .options(contains_eager(Luta.evento), joinedload(Luta.cinturao))
        .where(Participante.lutador_id == lutador_id)
        .order_by(Evento.data_hora.desc(), Luta.ordem)
    )
    return list(sessao.scalars(consulta))
