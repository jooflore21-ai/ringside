"""Cinturões: leitura pública; escrita e troca de campeão pelo administrador."""

from fastapi import APIRouter, Depends, Response, status

from app.api.dependencias import SessaoBanco, exige_admin
from app.api.rotas.documentacao import SOMENTE_ADMIN, conflito, invalido, nao_encontrado
from app.schemas.cinturao import (
    CinturaoDetalhe, CinturaoEntrada, CinturaoResumo, CoroacaoEntrada, UnificacaoEntrada,
)
from app.schemas.comum import IdNaUrl
from app.schemas.paginacao import Pagina, Pagina_, Tamanho
from app.servicos import cinturoes

router = APIRouter(prefix="/cinturoes", tags=["cinturões"])

TAMANHO_PUBLICO = 12

_404 = nao_encontrado(cinturoes.NAO_ENCONTRADO, "/cinturoes/999")
_409 = conflito(cinturoes.NOME_JA_CADASTRADO, "/cinturoes")
_422 = invalido("/cinturoes", "divisao", "Valor inválido. Use 'simples' ou 'duplas'.")


@router.get(
    "",
    response_model=Pagina[CinturaoResumo],
    summary="Cinturões ativos, com o campeão atual",
    responses={422: invalido("/cinturoes", "tamanho", "Deve ser menor ou igual a 50.")},
)
def listar(sessao: SessaoBanco, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PUBLICO) -> dict:
    itens, total = cinturoes.listar(sessao, somente_ativos=True, pagina=pagina, tamanho=tamanho)
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/{cinturao_id}",
    response_model=CinturaoDetalhe,
    summary="Um cinturão ativo: campeão atual, histórico de reinados e réplicas",
    responses={404: _404},
)
def detalhe(cinturao_id: IdNaUrl, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.detalhe(sessao, cinturao_id, somente_ativos=True)


@router.post(
    "",
    response_model=CinturaoDetalhe,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(exige_admin)],
    summary="Cria um cinturão (administrador)",
    responses={**SOMENTE_ADMIN, 409: _409, 422: _422},
)
def criar(dados: CinturaoEntrada, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.criar(sessao, dados)


@router.put(
    "/{cinturao_id}",
    response_model=CinturaoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Edita, desativa ou reativa um cinturão (administrador)",
    description="A divisão só pode mudar enquanto o cinturão não teve campeão.",
    responses={**SOMENTE_ADMIN, 404: _404, 409: conflito(cinturoes.DIVISAO_FIXA, "/cinturoes/1"), 422: _422},
)
def atualizar(cinturao_id: IdNaUrl, dados: CinturaoEntrada, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.atualizar(sessao, cinturao_id, dados)


@router.delete(
    "/{cinturao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(exige_admin)],
    summary="Desativa um cinturão, sem apagar o histórico (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404},
)
def desativar(cinturao_id: IdNaUrl, sessao: SessaoBanco) -> Response:
    cinturoes.desativar(sessao, cinturao_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{cinturao_id}/campeao",
    response_model=CinturaoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Coroa um novo campeão (administrador)",
    description="Cinturão de simples recebe `lutador_id`; de duplas, `faccao_id`. O reinado anterior é encerrado.",
    responses={
        **SOMENTE_ADMIN, 404: _404,
        409: conflito(cinturoes.INTERINO_EM_ABERTO, "/cinturoes/1/campeao"),
        422: invalido("/cinturoes/1/campeao", "lutador_id", "Escolha o lutador."),
    },
)
def coroar(cinturao_id: IdNaUrl, dados: CoroacaoEntrada, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.coroar(sessao, cinturao_id, dados)


@router.post(
    "/{cinturao_id}/vagar",
    response_model=CinturaoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="O campeão deixa o título; havendo interino, ele assume (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404, 409: conflito(cinturoes.SEM_CAMPEAO, "/cinturoes/1/vagar")},
)
def vagar(cinturao_id: IdNaUrl, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.vagar(sessao, cinturao_id)


@router.post(
    "/{cinturao_id}/interino",
    response_model=CinturaoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Coroa um campeão interino, sem encerrar o reinado do campeão (administrador)",
    responses={
        **SOMENTE_ADMIN, 404: _404,
        409: conflito(cinturoes.SEM_CAMPEAO_PARA_INTERINO, "/cinturoes/1/interino"),
        422: invalido("/cinturoes/1/interino", "lutador_id", "O interino não pode incluir quem já é o campeão."),
    },
)
def coroar_interino(cinturao_id: IdNaUrl, dados: CoroacaoEntrada, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.coroar_interino(sessao, cinturao_id, dados)


@router.post(
    "/{cinturao_id}/unificar",
    response_model=CinturaoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Unifica o título depois da luta entre campeão e interino (administrador)",
    responses={
        **SOMENTE_ADMIN, 404: _404,
        409: conflito(cinturoes.SEM_INTERINO, "/cinturoes/1/unificar"),
        422: invalido("/cinturoes/1/unificar", "vencedor", "Valor inválido. Use 'campeao' ou 'interino'."),
    },
)
def unificar(cinturao_id: IdNaUrl, dados: UnificacaoEntrada, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.unificar(sessao, cinturao_id, dados)


@router.post(
    "/{cinturao_id}/interino/encerrar",
    response_model=CinturaoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Encerra o interinato; o campeão continua (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404, 409: conflito(cinturoes.SEM_INTERINO, "/cinturoes/1/interino/encerrar")},
)
def encerrar_interino(cinturao_id: IdNaUrl, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.encerrar_interino(sessao, cinturao_id)
