"""Eventos: leitura pública; escrita e card de lutas pelo administrador."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.dependencias import SessaoBanco, exige_admin
from app.api.rotas.documentacao import SOMENTE_ADMIN, invalido, nao_encontrado
from app.schemas.comum import IdNaUrl
from app.schemas.evento import CardEntrada, EventoDetalhe, EventoEntrada, EventoResumo
from app.schemas.paginacao import Pagina, Pagina_, Tamanho
from app.servicos import eventos

router = APIRouter(prefix="/eventos", tags=["eventos"])

TAMANHO_PUBLICO = 12

Quando = Annotated[
    Literal["proximos", "passados"],
    Query(description="`proximos`: do mais perto ao mais longe. `passados`: do mais recente ao mais antigo."),
]

_404 = nao_encontrado(eventos.NAO_ENCONTRADO, "/eventos/999")
_422 = invalido("/eventos", "data_hora", "Informe a data com o fuso horário (ex.: -03:00).")


@router.get(
    "",
    response_model=Pagina[EventoResumo],
    summary="Eventos ativos: próximos ou passados",
    responses={422: invalido("/eventos", "quando", "Valor inválido. Use 'proximos' ou 'passados'.")},
)
def listar(
    sessao: SessaoBanco, quando: Quando = "proximos", pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PUBLICO,
) -> dict:
    itens, total = eventos.listar_publicos(
        sessao, proximos=quando == "proximos", pagina=pagina, tamanho=tamanho,
    )
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/{evento_id}",
    response_model=EventoDetalhe,
    summary="Um evento ativo: card de lutas e ingressos",
    responses={404: _404},
)
def detalhe(evento_id: IdNaUrl, sessao: SessaoBanco) -> EventoDetalhe:
    return eventos.detalhe(sessao, evento_id, somente_ativos=True)


@router.post(
    "",
    response_model=EventoDetalhe,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(exige_admin)],
    summary="Cria um evento (administrador)",
    responses={**SOMENTE_ADMIN, 422: _422},
)
def criar(dados: EventoEntrada, sessao: SessaoBanco) -> EventoDetalhe:
    return eventos.criar(sessao, dados)


@router.put(
    "/{evento_id}",
    response_model=EventoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Edita, desativa ou reativa um evento (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404, 422: _422},
)
def atualizar(evento_id: IdNaUrl, dados: EventoEntrada, sessao: SessaoBanco) -> EventoDetalhe:
    return eventos.atualizar(sessao, evento_id, dados)


@router.delete(
    "/{evento_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(exige_admin)],
    summary="Desativa um evento, sem apagar o registro (administrador)",
    responses={**SOMENTE_ADMIN, 404: _404},
)
def desativar(evento_id: IdNaUrl, sessao: SessaoBanco) -> Response:
    eventos.desativar(sessao, evento_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put(
    "/{evento_id}/lutas",
    response_model=EventoDetalhe,
    dependencies=[Depends(exige_admin)],
    summary="Substitui o card de lutas do evento, de uma vez (administrador)",
    responses={
        **SOMENTE_ADMIN, 404: _404,
        422: invalido("/eventos/1/lutas", "lutas.0.lutador_ids", "Este tipo de luta tem exatamente 2 lutadores."),
    },
)
def substituir_card(evento_id: IdNaUrl, dados: CardEntrada, sessao: SessaoBanco) -> EventoDetalhe:
    return eventos.substituir_card(sessao, evento_id, dados)
