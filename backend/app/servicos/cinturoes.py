"""Regras dos cinturões: nome único, coroação, interinato, unificação e vacância.

A regra "simples tem lutador, duplas tem facção" vive aqui porque cruza tabelas:
o banco só garante um campeão indiscutível e um interino em aberto por cinturão.
"""

from contextlib import contextmanager
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.erros import Conflito, DadoInvalido, NaoEncontrado
from app.models import Cinturao, Faccao, Lutador, Produto, Reinado, ReinadoLutador
from app.repositorios import cinturoes, faccoes, produtos
from app.schemas.cinturao import (
    CinturaoDetalhe, CinturaoEntrada, CinturaoResumo, CoroacaoEntrada, UnificacaoEntrada,
)
from app.servicos.tema_comum import confere_nome_livre, gravando

NOME_JA_CADASTRADO = "Já existe um cinturão com esse nome."
NAO_ENCONTRADO = "Cinturão não encontrado."
DIVISAO_FIXA = "Este cinturão já teve campeões: a divisão não pode mudar."
SEM_CAMPEAO = "Este cinturão já está vago."
SEM_CAMPEAO_PARA_INTERINO = "Não há campeão a substituir: coroe um campeão."
SEM_INTERINO = "Este cinturão não tem campeão interino."
INTERINO_EM_ABERTO = "Há um campeão interino: unifique o título ou encerre o interinato antes."
MINIMO_DUPLA = 2


def listar(sessao: Session, *, somente_ativos: bool, pagina: int, tamanho: int) -> tuple[list[Cinturao], int]:
    return cinturoes.listar_pagina(sessao, somente_ativos=somente_ativos, pagina=pagina, tamanho=tamanho)


def _obter(sessao: Session, cinturao_id: int) -> Cinturao:
    cinturao = cinturoes.buscar_por_id(sessao, cinturao_id)
    if cinturao is None:
        raise NaoEncontrado(NAO_ENCONTRADO)
    return cinturao


def _detalhe(sessao: Session, cinturao_id: int) -> CinturaoDetalhe:
    cinturao = _obter(sessao, cinturao_id)
    return CinturaoDetalhe.model_validate(
        {
            **dict(CinturaoResumo.model_validate(cinturao)),
            "descricao": cinturao.descricao,
            "reinados": sorted(cinturao.reinados, key=lambda r: (r.inicio, r.id), reverse=True),
            "produtos": produtos.listar_visiveis_ligados(sessao, Produto.cinturao_id, cinturao.id),
        },
        from_attributes=True,
    )


def detalhe(sessao: Session, cinturao_id: int, *, somente_ativos: bool) -> CinturaoDetalhe:
    cinturao = _obter(sessao, cinturao_id)
    if somente_ativos and not cinturao.ativo:
        raise NaoEncontrado(NAO_ENCONTRADO)
    return _detalhe(sessao, cinturao.id)


def _confere_nome(sessao: Session, nome: str, ignorar_id: int | None = None) -> None:
    confere_nome_livre(sessao, Cinturao, Cinturao.nome, nome, NOME_JA_CADASTRADO, ignorar_id)


def criar(sessao: Session, dados: CinturaoEntrada) -> CinturaoDetalhe:
    _confere_nome(sessao, dados.nome)
    with gravando(sessao, NOME_JA_CADASTRADO):
        cinturao = Cinturao(**dados.model_dump())
        sessao.add(cinturao)
    return _detalhe(sessao, cinturao.id)


def atualizar(sessao: Session, cinturao_id: int, dados: CinturaoEntrada) -> CinturaoDetalhe:
    cinturao = _obter(sessao, cinturao_id)
    _confere_nome(sessao, dados.nome, ignorar_id=cinturao.id)
    if dados.divisao != cinturao.divisao and cinturoes.teve_campeao(sessao, cinturao.id):
        raise Conflito(DIVISAO_FIXA)  # RN-17
    with gravando(sessao, NOME_JA_CADASTRADO):
        for campo, valor in dados.model_dump().items():
            setattr(cinturao, campo, valor)
    return _detalhe(sessao, cinturao.id)


def desativar(sessao: Session, cinturao_id: int) -> None:
    cinturao = _obter(sessao, cinturao_id)
    if cinturao.ativo:
        cinturao.ativo = False
        sessao.commit()


# --- Título -------------------------------------------------------------------


@contextmanager
def _titulo(sessao: Session, cinturao_id: int, *, exigir_ativo: bool = False):
    """Trava o cinturão durante o bloco: uma mudança de campeão por vez, tudo ou nada."""
    try:
        cinturao = cinturoes.travar(sessao, cinturao_id)
        if cinturao is None or (exigir_ativo and not cinturao.ativo):
            raise NaoEncontrado(NAO_ENCONTRADO)
        yield cinturao
        sessao.commit()
    except Exception:
        sessao.rollback()
        raise


def _campeoes(sessao: Session, cinturao: Cinturao, dados: CoroacaoEntrada) -> tuple[Faccao | None, list[Lutador]]:
    """Confere a combinação divisão × dado enviado e diz quem serão os campeões."""
    if cinturao.divisao == "simples":
        if dados.faccao_id is not None:
            raise DadoInvalido("faccao_id", "Cinturão de simples é conquistado por um lutador.")
        if dados.lutador_id is None:
            raise DadoInvalido("lutador_id", "Escolha o lutador.")
        lutador = sessao.get(Lutador, dados.lutador_id)
        if lutador is None or not lutador.ativo:
            raise DadoInvalido("lutador_id", "Lutador não encontrado ou inativo.")
        return None, [lutador]

    if dados.lutador_id is not None:
        raise DadoInvalido("lutador_id", "Cinturão de duplas é conquistado por uma facção.")
    if dados.faccao_id is None:
        raise DadoInvalido("faccao_id", "Escolha a facção.")
    faccao = faccoes.buscar_por_id(sessao, dados.faccao_id)
    if faccao is None or not faccao.ativo:
        raise DadoInvalido("faccao_id", "Facção não encontrada ou inativa.")
    membros = [m for m in faccao.membros if m.ativo]  # todos são campeões (RN-09)
    if len(membros) < MINIMO_DUPLA:
        raise DadoInvalido("faccao_id", f"A facção precisa ter pelo menos {MINIMO_DUPLA} membros ativos.")
    return faccao, membros


def _recusar_recoroacao(reinado: Reinado | None, faccao: Faccao | None, membros: list[Lutador], quem: str) -> None:
    """Coroar de novo quem já é campeão partiria o reinado em dois, sem volta."""
    if reinado is None:
        return
    mesmos = {c.lutador_id for c in reinado.campeoes} == {m.id for m in membros}
    if mesmos and reinado.faccao_id == (faccao.id if faccao else None):
        raise DadoInvalido("faccao_id" if faccao else "lutador_id", f"Este já é o {quem}.")


def _inicio(pedido: datetime | None, agora: datetime, limites: list[tuple[datetime | None, str]]) -> datetime:
    """A data pedida (ou agora), recusada se for futura ou anterior a algum dos limites."""
    inicio = pedido or agora
    if inicio > agora:
        raise DadoInvalido("inicio", "O início não pode ser no futuro.")
    for limite, mensagem in limites:
        if limite is not None and inicio < limite:
            raise DadoInvalido("inicio", mensagem)
    return inicio


def _novo_reinado(sessao: Session, cinturao: Cinturao, faccao, membros, inicio, *, interino: bool) -> None:
    sessao.add(Reinado(
        cinturao_id=cinturao.id, faccao=faccao, inicio=inicio, interino=interino,
        campeoes=[ReinadoLutador(lutador=lutador) for lutador in membros],
    ))


def coroar(sessao: Session, cinturao_id: int, dados: CoroacaoEntrada) -> CinturaoDetalhe:
    """Encerra o reinado atual e abre o novo na mesma transação (RN-10)."""
    with _titulo(sessao, cinturao_id, exigir_ativo=True) as cinturao:
        if cinturoes.reinado_interino(sessao, cinturao.id) is not None:
            raise Conflito(INTERINO_EM_ABERTO)  # RN-21
        faccao, membros = _campeoes(sessao, cinturao, dados)
        atual = cinturoes.reinado_atual(sessao, cinturao.id)
        _recusar_recoroacao(atual, faccao, membros, "campeão atual")
        limites = (
            [(atual.campeao_desde, "O início não pode ser anterior ao do reinado atual.")]
            if atual is not None
            else [(cinturoes.ultimo_fim(sessao, cinturao.id), "O início não pode ser anterior ao fim do último reinado.")]
        )
        inicio = _inicio(dados.inicio, datetime.now(timezone.utc), limites)
        if atual is not None:
            atual.fim = inicio
            sessao.flush()  # fecha antes de abrir: só pode haver um indiscutível em aberto
        _novo_reinado(sessao, cinturao, faccao, membros, inicio, interino=False)
    return _detalhe(sessao, cinturao_id)


def coroar_interino(sessao: Session, cinturao_id: int, dados: CoroacaoEntrada) -> CinturaoDetalhe:
    """O campeão continua; o interino corre junto até a unificação (RN-19)."""
    with _titulo(sessao, cinturao_id, exigir_ativo=True) as cinturao:
        atual = cinturoes.reinado_atual(sessao, cinturao.id)
        if atual is None:
            raise Conflito(SEM_CAMPEAO_PARA_INTERINO)
        faccao, membros = _campeoes(sessao, cinturao, dados)
        donos = {c.lutador_id for c in atual.campeoes}
        mesma_faccao = faccao is not None and faccao.id == atual.faccao_id
        if mesma_faccao or donos & {m.id for m in membros}:
            raise DadoInvalido(
                "faccao_id" if faccao is not None else "lutador_id", "O interino não pode incluir quem já é o campeão."
            )
        anterior = cinturoes.reinado_interino(sessao, cinturao.id)
        _recusar_recoroacao(anterior, faccao, membros, "campeão interino atual")
        limites = [
            (atual.campeao_desde, "O início não pode ser anterior ao do campeão."),
            (cinturoes.ultimo_fim(sessao, cinturao.id, interinos=True),
             "O início não pode ser anterior ao fim do último interinato."),
            (anterior.inicio if anterior else None, "O início não pode ser anterior ao do interino atual."),
        ]
        inicio = _inicio(dados.inicio, datetime.now(timezone.utc), limites)
        if anterior is not None:
            anterior.fim = inicio
            sessao.flush()
        _novo_reinado(sessao, cinturao, faccao, membros, inicio, interino=True)
    return _detalhe(sessao, cinturao_id)


def _exigir_interino(sessao: Session, cinturao_id: int) -> Reinado:
    interino = cinturoes.reinado_interino(sessao, cinturao_id)
    if interino is None:
        raise Conflito(SEM_INTERINO)
    return interino


def _promover(sessao: Session, atual: Reinado, interino: Reinado, quando: datetime) -> None:
    atual.fim = quando
    sessao.flush()  # o indiscutível sai antes de o interino assumir o lugar
    interino.unificado_em = quando


def unificar(sessao: Session, cinturao_id: int, dados: UnificacaoEntrada) -> CinturaoDetalhe:
    """Campeão e interino se enfrentaram: um reinado termina e o outro segue como indiscutível (RN-20)."""
    with _titulo(sessao, cinturao_id) as cinturao:
        interino = _exigir_interino(sessao, cinturao.id)
        atual = cinturoes.reinado_atual(sessao, cinturao.id)
        agora = datetime.now(timezone.utc)
        if dados.vencedor == "campeao":
            interino.fim = agora
        else:
            _promover(sessao, atual, interino, agora)
    return _detalhe(sessao, cinturao_id)


def encerrar_interino(sessao: Session, cinturao_id: int) -> CinturaoDetalhe:
    with _titulo(sessao, cinturao_id) as cinturao:
        _exigir_interino(sessao, cinturao.id).fim = datetime.now(timezone.utc)
    return _detalhe(sessao, cinturao_id)


def vagar(sessao: Session, cinturao_id: int) -> CinturaoDetalhe:
    """O campeão deixa o título. Havendo interino, ele assume como indiscutível (RN-11)."""
    with _titulo(sessao, cinturao_id) as cinturao:
        atual = cinturoes.reinado_atual(sessao, cinturao.id)
        if atual is None:
            raise Conflito(SEM_CAMPEAO)
        agora = datetime.now(timezone.utc)
        interino = cinturoes.reinado_interino(sessao, cinturao.id)
        if interino is None:
            atual.fim = agora
        else:
            _promover(sessao, atual, interino, agora)
    return _detalhe(sessao, cinturao_id)
