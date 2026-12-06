"""Regras das facções: nome único e desativação sem desfazer o vínculo dos membros (RN-05)."""

from sqlalchemy.orm import Session

from app.core.erros import NaoEncontrado
from app.models import Faccao, Produto
from app.repositorios import faccoes, produtos
from app.schemas.faccao import FaccaoDetalhe, FaccaoEntrada, FaccaoResumo
from app.servicos.tema_comum import confere_nome_livre, gravando

NOME_JA_CADASTRADO = "Já existe uma facção com esse nome."
NAO_ENCONTRADA = "Facção não encontrada."


def listar(sessao: Session, *, somente_ativas: bool, pagina: int, tamanho: int) -> tuple[list[Faccao], int]:
    return faccoes.listar_pagina(sessao, somente_ativas=somente_ativas, pagina=pagina, tamanho=tamanho)


def _obter(sessao: Session, faccao_id: int) -> Faccao:
    faccao = faccoes.buscar_por_id(sessao, faccao_id)
    if faccao is None:
        raise NaoEncontrado(NAO_ENCONTRADA)
    return faccao


def _detalhe(sessao: Session, faccao: Faccao) -> FaccaoDetalhe:
    return FaccaoDetalhe.model_validate(
        {
            **dict(FaccaoResumo.model_validate(faccao)),
            "descricao": faccao.descricao,
            "membros": sorted(faccao.membros, key=lambda m: m.nome_ringue.lower()),
            "titulos": faccoes.titulos(sessao, faccao.id),
            "produtos": produtos.listar_visiveis_ligados(sessao, Produto.faccao_id, faccao.id),
        },
        from_attributes=True,
    )


def detalhe(sessao: Session, faccao_id: int, *, somente_ativas: bool) -> FaccaoDetalhe:
    faccao = _obter(sessao, faccao_id)
    if somente_ativas and not faccao.ativo:
        raise NaoEncontrado(NAO_ENCONTRADA)
    return _detalhe(sessao, faccao)


def _confere_nome(sessao: Session, nome: str, ignorar_id: int | None = None) -> None:
    confere_nome_livre(sessao, Faccao, Faccao.nome, nome, NOME_JA_CADASTRADO, ignorar_id)


def criar(sessao: Session, dados: FaccaoEntrada) -> FaccaoDetalhe:
    _confere_nome(sessao, dados.nome)
    with gravando(sessao, NOME_JA_CADASTRADO):
        faccao = Faccao(**dados.model_dump())
        sessao.add(faccao)
    return _detalhe(sessao, faccao)


def atualizar(sessao: Session, faccao_id: int, dados: FaccaoEntrada) -> FaccaoDetalhe:
    faccao = _obter(sessao, faccao_id)
    _confere_nome(sessao, dados.nome, ignorar_id=faccao.id)
    with gravando(sessao, NOME_JA_CADASTRADO):
        for campo, valor in dados.model_dump().items():
            setattr(faccao, campo, valor)
    return _detalhe(sessao, faccao)


def desativar(sessao: Session, faccao_id: int) -> None:
    faccao = _obter(sessao, faccao_id)
    if faccao.ativo:
        faccao.ativo = False
        sessao.commit()
