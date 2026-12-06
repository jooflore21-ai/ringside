"""Regras dos lutadores: nome de ringue único, facção ativa e desativação sem apagar o histórico."""

from sqlalchemy.orm import Session

from app.core.erros import DadoInvalido, NaoEncontrado
from app.models import Faccao, Lutador, Produto
from app.repositorios import lutadores, produtos
from app.schemas.lutador import LutadorDetalhe, LutadorEntrada, LutadorResumo
from app.servicos.tema_comum import confere_nome_livre, gravando, termo

NOME_JA_CADASTRADO = "Já existe um lutador com esse nome de ringue."
NAO_ENCONTRADO = "Lutador não encontrado."
FACCAO_INEXISTENTE = "Facção não encontrada."
FACCAO_INATIVA = "A facção está inativa. Reative-a ou escolha outra."


def listar(
    sessao: Session, *, somente_ativos: bool, busca: str | None = None, alinhamento: str | None = None,
    faccao_id: int | None = None, pagina: int, tamanho: int,
) -> tuple[list[Lutador], int]:
    return lutadores.listar_pagina(
        sessao, somente_ativos=somente_ativos, busca=termo(busca), alinhamento=alinhamento,
        faccao_id=faccao_id, pagina=pagina, tamanho=tamanho,
    )


def _obter(sessao: Session, lutador_id: int) -> Lutador:
    lutador = lutadores.buscar_por_id(sessao, lutador_id)
    if lutador is None:
        raise NaoEncontrado(NAO_ENCONTRADO)
    return lutador


def _detalhe(sessao: Session, lutador: Lutador) -> LutadorDetalhe:
    resumo = LutadorResumo.model_validate(lutador)
    return LutadorDetalhe.model_validate(
        {
            **dict(resumo),
            "bio": lutador.bio,
            "titulos": lutadores.titulos(sessao, lutador.id),
            "lutas": lutadores.lutas(sessao, lutador.id),
            "produtos": produtos.listar_visiveis_ligados(sessao, Produto.lutador_id, lutador.id),
        },
        from_attributes=True,
    )


def detalhe(sessao: Session, lutador_id: int, *, somente_ativos: bool) -> LutadorDetalhe:
    lutador = _obter(sessao, lutador_id)
    if somente_ativos and not lutador.ativo:
        raise NaoEncontrado(NAO_ENCONTRADO)  # RN-02: para o público, inativo não existe
    return _detalhe(sessao, lutador)


def _faccao(sessao: Session, faccao_id: int | None, *, atual: int | None) -> Faccao | None:
    if faccao_id is None:
        return None
    faccao = sessao.get(Faccao, faccao_id)
    if faccao is None:
        raise DadoInvalido("faccao_id", FACCAO_INEXISTENTE)
    # RN-05: só entra em facção ativa; quem já estava nela continua.
    if not faccao.ativo and faccao_id != atual:
        raise DadoInvalido("faccao_id", FACCAO_INATIVA)
    return faccao


def _confere_nome(sessao: Session, nome: str, ignorar_id: int | None = None) -> None:
    confere_nome_livre(sessao, Lutador, Lutador.nome_ringue, nome, NOME_JA_CADASTRADO, ignorar_id)


def criar(sessao: Session, dados: LutadorEntrada) -> LutadorDetalhe:
    _confere_nome(sessao, dados.nome_ringue)
    faccao = _faccao(sessao, dados.faccao_id, atual=None)
    with gravando(sessao, NOME_JA_CADASTRADO):
        lutador = Lutador(**dados.model_dump(exclude={"faccao_id"}), faccao=faccao)
        sessao.add(lutador)
    return _detalhe(sessao, lutador)


def atualizar(sessao: Session, lutador_id: int, dados: LutadorEntrada) -> LutadorDetalhe:
    lutador = _obter(sessao, lutador_id)
    _confere_nome(sessao, dados.nome_ringue, ignorar_id=lutador.id)
    faccao = _faccao(sessao, dados.faccao_id, atual=lutador.faccao_id)
    with gravando(sessao, NOME_JA_CADASTRADO):
        for campo, valor in dados.model_dump(exclude={"faccao_id"}).items():
            setattr(lutador, campo, valor)
        lutador.faccao = faccao
    return _detalhe(sessao, lutador)


def desativar(sessao: Session, lutador_id: int) -> None:
    lutador = _obter(sessao, lutador_id)
    if lutador.ativo:
        lutador.ativo = False
        sessao.commit()
