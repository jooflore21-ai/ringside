"""Lutadores: leitura pública e escrita do administrador. Regras em servicos/lutadores.py."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.dependencias import SessaoBanco, exige_admin
from app.api.rotas.documentacao import SOMENTE_ADMIN, conflito, invalido, nao_encontrado
from app.schemas.comum import INT_MAXIMO, IdNaUrl
from app.schemas.lutador import Alinhamento, LutadorDetalhe, LutadorEntrada, LutadorResumo
from app.schemas.paginacao import Pagina, Pagina_, Tamanho
from app.servicos import lutadores

router = APIRouter(prefix="/lutadores", tags=["lutadores"])

TAMANHO_PUBLICO = 12

Busca = Annotated[str | None, Query(max_length=100, description="Parte do nome; ignora maiúsculas e acentos.")]
FaccaoFiltro = Annotated[int | None, Query(ge=1, le=INT_MAXIMO, description="Id da facção.")]

_404 = nao_encontrado(lutadores.NAO_ENCONTRADO, "/lutadores/999")
_409 = conflito(lutadores.NOME_JA_CADASTRADO, "/lutadores")
_422 = invalido("/lutadores", "faccao_id", lutadores.FACCAO_INATIVA)


@router.get(
    "",
    response_model=Pagina[LutadorResumo],
    summary="Elenco: lutadores ativos, com busca, filtros e paginação",
    responses={422: invalido("/lutadores", "alinhamento", "Valor inválido. Use 'face' ou 'heel'.")},
)
def listar(
    sessao: SessaoBanco, busca: Busca = None, alinhamento: Alinhamento | None = None,
    faccao: FaccaoFiltro = None, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PUBLICO,
) -> dict:
    itens, total = lutadores.listar(
        sessao, somente_ativos=True, busca=busca, alinhamento=alinhamento, faccao_id=faccao,
        pagina=pagina, tamanho=tamanho,
    )
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/{lutador_id}",
    response_model=LutadorDetalhe,
    summary="Ficha de um lutador ativo: facção, títulos, lutas e produtos",
    responses={404: _404},
)
def detalhe(lutador_id: IdNaUrl, sessao: SessaoBanco) -> LutadorDetalhe:
    return lutadores.detalhe(sessao, lutador_id, somente_ativos=True)


@router.post(
    "",
    response_model=LutadorDetalhe,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(exige_admin)],
    summary="Cria um lutador (administrador)",
    responses={**SOMENTE_ADMIN, 409: _409, 422: _422},
)
def criar(dados: LutadorEntrada, sessao: SessaoBanco) -> LutadorDetalhe:
    return lutadores.criar(sessao, dados)


@router.put(
    "/{lutador_id}",
    response_model=LutadorDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Edita, desativa ou reativa um lutador (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404, 409: _409, 422: _422},
)
def atualizar(lutador_id: IdNaUrl, dados: LutadorEntrada, sessao: SessaoBanco) -> LutadorDetalhe:
    return lutadores.atualizar(sessao, lutador_id, dados)


@router.delete(
    "/{lutador_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(exige_admin)],
    summary="Desativa um lutador, sem apagar o histórico (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404},
)
def desativar(lutador_id: IdNaUrl, sessao: SessaoBanco) -> Response:
    lutadores.desativar(sessao, lutador_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
