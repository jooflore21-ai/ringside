"""Listagens da área administrativa: incluem os registros inativos.

Ficam em /admin para que as rotas públicas (/categorias, /produtos) mostrem só o que está ativo,
sem comportamento diferente por perfil.
"""

from fastapi import APIRouter, Depends

from app.api.dependencias import SessaoBanco, exige_admin
from app.core.erros import exemplo_problema
from app.models import Categoria, Produto
from app.schemas.categoria import CategoriaSaida
from app.schemas.comum import IdNaUrl
from app.schemas.paginacao import TAMANHO_PADRAO, Pagina, Pagina_, Tamanho
from app.schemas.produto import ProdutoSaida
from app.servicos import categorias, produtos

router = APIRouter(prefix="/admin", tags=["administração"], dependencies=[Depends(exige_admin)])

_NAO_AUTENTICADO = exemplo_problema(
    401, "nao-autenticado", "Autenticação necessária",
    "Envie o token no cabeçalho Authorization: Bearer.", "/admin/categorias",
)
_SEM_PERMISSAO = exemplo_problema(
    403, "sem-permissao", "Acesso negado", "Apenas administradores podem acessar este recurso.",
    "/admin/categorias",
)
SOMENTE_ADMIN = {401: _NAO_AUTENTICADO, 403: _SEM_PERMISSAO}


@router.get(
    "/categorias",
    response_model=list[CategoriaSaida],
    summary="Lista todas as categorias, inclusive as inativas",
    responses=SOMENTE_ADMIN,
)
def listar_categorias(sessao: SessaoBanco) -> list[Categoria]:
    return categorias.listar_todas(sessao)


@router.get(
    "/produtos",
    response_model=Pagina[ProdutoSaida],
    summary="Lista todos os produtos, inclusive os inativos, com paginação",
    responses=SOMENTE_ADMIN,
)
def listar_produtos(sessao: SessaoBanco, pagina: Pagina_ = 1, tamanho: Tamanho = TAMANHO_PADRAO) -> dict:
    itens, total = produtos.listar(sessao, pagina=pagina, tamanho=tamanho)
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get(
    "/produtos/{produto_id}",
    response_model=ProdutoSaida,
    summary="Mostra um produto, ativo ou não",
    responses={
        **SOMENTE_ADMIN,
        404: exemplo_problema(404, "nao-encontrado", "Recurso não encontrado", produtos.NAO_ENCONTRADO,
                              "/admin/produtos/999"),
    },
)
def obter_produto(produto_id: IdNaUrl, sessao: SessaoBanco) -> Produto:
    return produtos.obter(sessao, produto_id)
