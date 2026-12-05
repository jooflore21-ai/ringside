"""Regras dos eventos e do card de lutas."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.erros import DadoInvalido, NaoEncontrado
from app.models import Cinturao, Evento, Luta, Lutador, Participante, Produto
from app.repositorios import eventos, produtos
from app.schemas.evento import CardEntrada, EventoDetalhe, EventoEntrada, EventoResumo, LutaEntrada

NAO_ENCONTRADO = "Evento não encontrado."
PARTICIPANTES_POR_TIPO = {"simples": 2, "triple_threat": 3}
LUTADORES_POR_TIME = 2


def listar_publicos(sessao: Session, *, proximos: bool, pagina: int, tamanho: int) -> tuple[list[Evento], int]:
    return eventos.listar_publicos(
        sessao, proximos=proximos, agora=datetime.now(timezone.utc), pagina=pagina, tamanho=tamanho,
    )


def listar_todos(sessao: Session, *, pagina: int, tamanho: int) -> tuple[list[Evento], int]:
    return eventos.listar_todos(sessao, pagina=pagina, tamanho=tamanho)


def _obter(sessao: Session, evento_id: int) -> Evento:
    evento = eventos.buscar_por_id(sessao, evento_id)
    if evento is None:
        raise NaoEncontrado(NAO_ENCONTRADO)
    return evento


def _detalhe(sessao: Session, evento_id: int) -> EventoDetalhe:
    evento = _obter(sessao, evento_id)
    return EventoDetalhe.model_validate(
        {
            **dict(EventoResumo.model_validate(evento)),
            "descricao": evento.descricao,
            "lutas": evento.lutas,
            "ingressos": produtos.listar_visiveis_ligados(sessao, Produto.evento_id, evento.id),
        },
        from_attributes=True,
    )


def detalhe(sessao: Session, evento_id: int, *, somente_ativos: bool) -> EventoDetalhe:
    evento = _obter(sessao, evento_id)
    if somente_ativos and not evento.ativo:
        raise NaoEncontrado(NAO_ENCONTRADO)
    return _detalhe(sessao, evento.id)


def criar(sessao: Session, dados: EventoEntrada) -> EventoDetalhe:
    evento = Evento(**dados.model_dump())
    sessao.add(evento)
    sessao.commit()
    return _detalhe(sessao, evento.id)


def atualizar(sessao: Session, evento_id: int, dados: EventoEntrada) -> EventoDetalhe:
    evento = _obter(sessao, evento_id)
    for campo, valor in dados.model_dump().items():
        setattr(evento, campo, valor)
    sessao.commit()
    return _detalhe(sessao, evento.id)


def desativar(sessao: Session, evento_id: int) -> None:
    evento = _obter(sessao, evento_id)
    if evento.ativo:
        evento.ativo = False
        sessao.commit()


def _elenco(posicao: int, luta: LutaEntrada) -> list[tuple[int, int | None]]:
    """Confere a forma da luta e devolve [(lutador_id, time)]."""
    campo = f"lutas.{posicao}"
    if luta.tipo == "duplas":
        if luta.lutador_ids:
            raise DadoInvalido(f"{campo}.lutador_ids", "Em luta de duplas, informe os times.")
        if luta.times is None or [len(t) for t in luta.times] != [LUTADORES_POR_TIME] * 2:
            raise DadoInvalido(f"{campo}.times", "Luta de duplas tem dois times de 2 lutadores.")
        elenco = [(i, numero) for numero, time in enumerate(luta.times, start=1) for i in time]
        onde = f"{campo}.times"
    else:
        if luta.times is not None:
            raise DadoInvalido(f"{campo}.times", "Só luta de duplas tem times.")
        esperado = PARTICIPANTES_POR_TIPO[luta.tipo]
        if len(luta.lutador_ids) != esperado:
            raise DadoInvalido(f"{campo}.lutador_ids", f"Este tipo de luta tem exatamente {esperado} lutadores.")
        elenco = [(i, None) for i in luta.lutador_ids]
        onde = f"{campo}.lutador_ids"
    if len({i for i, _ in elenco}) != len(elenco):
        raise DadoInvalido(onde, "Um lutador aparece mais de uma vez.")
    return elenco


def _ids(luta: LutaEntrada) -> list[int]:
    return [*luta.lutador_ids, *(i for time in luta.times or [] for i in time)]


def _existentes(sessao: Session, modelo, ids: set[int]) -> dict:
    if not ids:
        return {}
    return {r.id: r for r in sessao.scalars(select(modelo).where(modelo.id.in_(ids)))}


def _mesma_luta(antigas: list[Luta], posicao: int, ids: set[int]) -> list[Luta]:
    """Lutas do card gravado que correspondem a esta: mesma posição ou mesmos participantes."""
    return [a for a in antigas if a.ordem == posicao + 1 or {p.lutador_id for p in a.participantes} == ids]


def _confere_luta(
    posicao: int, luta: LutaEntrada, lutadores: dict, cinturoes: dict, antigas: list[Luta],
) -> list[tuple[int, int | None]]:
    elenco = _elenco(posicao, luta)
    antes = _mesma_luta(antigas, posicao, {i for i, _ in elenco})
    # Quem foi desativado depois continua na luta em que já estava, mas não entra em outra.
    ja_estavam = {p.lutador_id for a in antes for p in a.participantes}
    if any(i not in lutadores or (not lutadores[i].ativo and i not in ja_estavam) for i, _ in elenco):
        campo = "times" if luta.tipo == "duplas" else "lutador_ids"
        raise DadoInvalido(f"lutas.{posicao}.{campo}", "Há lutador inexistente ou inativo.")
    # Qualquer cinturão ativo vale em qualquer tipo de luta (RN-08).
    if luta.cinturao_id is not None:
        cinturao = cinturoes.get(luta.cinturao_id)
        if cinturao is None or (not cinturao.ativo and all(a.cinturao_id != cinturao.id for a in antes)):
            raise DadoInvalido(f"lutas.{posicao}.cinturao_id", "Cinturão não encontrado ou inativo.")
    return elenco


def substituir_card(sessao: Session, evento_id: int, dados: CardEntrada) -> EventoDetalhe:
    """Troca o card inteiro em uma transação: ou grava tudo, ou o card antigo fica (RN-06)."""
    try:
        if eventos.travar(sessao, evento_id) is None:
            raise NaoEncontrado(NAO_ENCONTRADO)
        antigas = list(sessao.scalars(select(Luta).where(Luta.evento_id == evento_id)))
        lutadores = _existentes(sessao, Lutador, {i for luta in dados.lutas for i in _ids(luta)})
        cinturoes = _existentes(sessao, Cinturao, {l.cinturao_id for l in dados.lutas if l.cinturao_id})
        elencos = [
            _confere_luta(posicao, luta, lutadores, cinturoes, antigas) for posicao, luta in enumerate(dados.lutas)
        ]

        eventos.apagar_card(sessao, evento_id)  # sai antes de entrar: a posição é única no evento
        for ordem, (luta, elenco) in enumerate(zip(dados.lutas, elencos), start=1):
            sessao.add(Luta(
                evento_id=evento_id, ordem=ordem, tipo=luta.tipo, cinturao_id=luta.cinturao_id,
                participantes=[Participante(lutador_id=i, time=time) for i, time in elenco],
            ))
        sessao.commit()
    except Exception:
        sessao.rollback()
        raise
    return _detalhe(sessao, evento_id)
