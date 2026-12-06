"""Facções: leitura pública e escrita do administrador. Regras em servicos/faccoes.py."""

from fastapi import APIRouter, Depends, Response, status

from app.api.dependencias import SessaoBanco, exige_admin
from app.api.rotas.documentacao import SOMENTE_ADMIN, conflito, invalido, nao_encontrado
from app.schemas.comum import IdNaUrl
from app.schemas.faccao import FaccaoDetalhe, FaccaoEntrada, FaccaoResumo
from app.schemas.paginacao import Pagina, Pagina_, Tamanho
from app.servicos import faccoes

router = APIRouter(prefix="/faccoes", tags=["facções"])

TAMANHO_PUBLICO = 12

_404 = nao_encontrado(faccoes.NAO_ENCONTRADA, "/faccoes/999")
_409 = conflito(faccoes.NOME_JA_CADASTRADO, "/faccoes")
_422 = invalido("/faccoes", "nome", "Use pelo menos 2 caracteres.")


@router.get(
    "",
    response_model=Pagina[FaccaoResumo],
    summary="Facções ativas, com paginação",
    responses={422: invalido("/faccoes", "tamanho", "Deve ser menor ou igual a 50.")},
)
def listar(sessao: SessaoBanco, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PUBLICO) -> dict:
    itens, total = faccoes.listar(sessao, somente_ativas=True, pagina=pagina, tamanho=tamanho)
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/{faccao_id}",
    response_model=FaccaoDetalhe,
    summary="Uma facção ativa: membros, títulos e produtos",
    responses={404: _404},
)
def detalhe(faccao_id: IdNaUrl, sessao: SessaoBanco) -> FaccaoDetalhe:
    return faccoes.detalhe(sessao, faccao_id, somente_ativas=True)


@router.post(
    "",
    response_model=FaccaoDetalhe,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(exige_admin)],
    summary="Cria uma facção (administrador)",
    responses={**SOMENTE_ADMIN, 409: _409, 422: _422},
)
def criar(dados: FaccaoEntrada, sessao: SessaoBanco) -> FaccaoDetalhe:
    return faccoes.criar(sessao, dados)


@router.put(
    "/{faccao_id}",
    response_model=FaccaoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Edita, desativa ou reativa uma facção (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404, 409: _409, 422: _422},
)
def atualizar(faccao_id: IdNaUrl, dados: FaccaoEntrada, sessao: SessaoBanco) -> FaccaoDetalhe:
    return faccoes.atualizar(sessao, faccao_id, dados)


@router.delete(
    "/{faccao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(exige_admin)],
    summary="Desativa uma facção; os membros continuam vinculados (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404},
)
def desativar(faccao_id: IdNaUrl, sessao: SessaoBanco) -> Response:
    faccoes.desativar(sessao, faccao_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
