"""Vitrine pública: sem login, e a resposta não depende de quem pede.

A escrita de produtos (administrador) está em rotas_produtos.py, no mesmo prefixo;
o método HTTP separa as duas.
"""

from typing import Annotated

from fastapi import APIRouter, Query

from app.api.dependencias import SessaoBanco
from app.core.erros import exemplo_problema
from app.models import Produto
from app.schemas.comum import INT_MAXIMO, IdNaUrl
from app.schemas.paginacao import Pagina, Pagina_, Tamanho
from app.schemas.produto import ProdutoPublico
from app.servicos import vitrine

router = APIRouter(prefix="/produtos", tags=["vitrine"])

TAMANHO_VITRINE = 12

Busca = Annotated[str | None, Query(max_length=100, description="Parte do nome; ignora maiúsculas e acentos.")]
CategoriaFiltro = Annotated[
    int | None, Query(ge=1, le=INT_MAXIMO, description="Id da categoria. Inexistente ou inativa: lista vazia.")
]


@router.get(
    "",
    response_model=Pagina[ProdutoPublico],
    summary="Catálogo: produtos ativos, com busca, filtro e paginação",
    responses={
        422: exemplo_problema(
            422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.",
            "/produtos", erros=[{"campo": "tamanho", "mensagem": "Deve ser menor ou igual a 50."}],
        ),
    },
)
def listar(
    sessao: SessaoBanco, busca: Busca = None, categoria: CategoriaFiltro = None,
    pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_VITRINE,
) -> dict:
    itens, total = vitrine.listar(
        sessao, busca=busca, categoria_id=categoria, pagina=pagina, tamanho=tamanho,
    )
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/{produto_id}",
    response_model=ProdutoPublico,
    summary="Detalhe de um produto ativo",
    responses={
        404: exemplo_problema(404, "nao-encontrado", "Recurso não encontrado", vitrine.NAO_ENCONTRADO,
                              "/produtos/999"),
    },
)
def detalhe(produto_id: IdNaUrl, sessao: SessaoBanco) -> Produto:
    return vitrine.obter(sessao, produto_id)
