"""Área administrativa do tema: listas com os inativos e a leitura de um registro para edição."""

from fastapi import APIRouter, Depends

from app.api.dependencias import SessaoBanco, exige_admin
from app.api.rotas.documentacao import SOMENTE_ADMIN, nao_encontrado
from app.schemas.cinturao import CinturaoDetalhe, CinturaoResumo
from app.schemas.comum import IdNaUrl
from app.schemas.evento import EventoDetalhe, EventoResumo
from app.schemas.faccao import FaccaoDetalhe, FaccaoResumo
from app.schemas.lutador import LutadorDetalhe, LutadorResumo
from app.schemas.paginacao import TAMANHO_PADRAO, Pagina, Pagina_, Tamanho
from app.servicos import cinturoes, eventos, faccoes, lutadores

router = APIRouter(prefix="/admin", tags=["administração"], dependencies=[Depends(exige_admin)])


@router.get(
    "/lutadores", response_model=Pagina[LutadorResumo], responses=SOMENTE_ADMIN,
    summary="Lista todos os lutadores, inclusive os inativos",
)
def listar_lutadores(sessao: SessaoBanco, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PADRAO) -> dict:
    itens, total = lutadores.listar(sessao, somente_ativos=False, pagina=pagina, tamanho=tamanho)
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/lutadores/{lutador_id}", response_model=LutadorDetalhe,
    responses={**SOMENTE_ADMIN, 404: nao_encontrado(lutadores.NAO_ENCONTRADO, "/admin/lutadores/999")},
    summary="Mostra um lutador, ativo ou não",
)
def obter_lutador(lutador_id: IdNaUrl, sessao: SessaoBanco) -> LutadorDetalhe:
    return lutadores.detalhe(sessao, lutador_id, somente_ativos=False)


@router.get(
    "/faccoes", response_model=Pagina[FaccaoResumo], responses=SOMENTE_ADMIN,
    summary="Lista todas as facções, inclusive as inativas",
)
def listar_faccoes(sessao: SessaoBanco, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PADRAO) -> dict:
    itens, total = faccoes.listar(sessao, somente_ativas=False, pagina=pagina, tamanho=tamanho)
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/faccoes/{faccao_id}", response_model=FaccaoDetalhe,
    responses={**SOMENTE_ADMIN, 404: nao_encontrado(faccoes.NAO_ENCONTRADA, "/admin/faccoes/999")},
    summary="Mostra uma facção, ativa ou não",
)
def obter_faccao(faccao_id: IdNaUrl, sessao: SessaoBanco) -> FaccaoDetalhe:
    return faccoes.detalhe(sessao, faccao_id, somente_ativas=False)


@router.get(
    "/cinturoes", response_model=Pagina[CinturaoResumo], responses=SOMENTE_ADMIN,
    summary="Lista todos os cinturões, inclusive os inativos",
)
def listar_cinturoes(sessao: SessaoBanco, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PADRAO) -> dict:
    itens, total = cinturoes.listar(sessao, somente_ativos=False, pagina=pagina, tamanho=tamanho)
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/cinturoes/{cinturao_id}", response_model=CinturaoDetalhe,
    responses={**SOMENTE_ADMIN, 404: nao_encontrado(cinturoes.NAO_ENCONTRADO, "/admin/cinturoes/999")},
    summary="Mostra um cinturão, ativo ou não",
)
def obter_cinturao(cinturao_id: IdNaUrl, sessao: SessaoBanco) -> CinturaoDetalhe:
    return cinturoes.detalhe(sessao, cinturao_id, somente_ativos=False)


@router.get(
    "/eventos", response_model=Pagina[EventoResumo], responses=SOMENTE_ADMIN,
    summary="Lista todos os eventos, inclusive os inativos, do mais distante ao mais antigo",
)
def listar_eventos(sessao: SessaoBanco, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PADRAO) -> dict:
    itens, total = eventos.listar_todos(sessao, pagina=pagina, tamanho=tamanho)
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/eventos/{evento_id}", response_model=EventoDetalhe,
    responses={**SOMENTE_ADMIN, 404: nao_encontrado(eventos.NAO_ENCONTRADO, "/admin/eventos/999")},
    summary="Mostra um evento, ativo ou não, com o card",
)
def obter_evento(evento_id: IdNaUrl, sessao: SessaoBanco) -> EventoDetalhe:
    return eventos.detalhe(sessao, evento_id, somente_ativos=False)
