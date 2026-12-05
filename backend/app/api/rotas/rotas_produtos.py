"""Produtos (escrita do administrador). As regras estão em servicos/produtos.py.

A listagem pública (`GET /produtos`, só produtos ativos) entra na fase 3.
"""

from fastapi import APIRouter, Depends, Response, status

from app.api.dependencias import SessaoBanco, exige_admin
from app.core.erros import exemplo_problema
from app.models import Produto
from app.schemas.comum import IdNaUrl
from app.schemas.produto import ProdutoEntrada, ProdutoSaida
from app.servicos import produtos

router = APIRouter(prefix="/produtos", tags=["produtos"], dependencies=[Depends(exige_admin)])

NAO_AUTENTICADO = exemplo_problema(
    401, "nao-autenticado", "Autenticação necessária",
    "Envie o token no cabeçalho Authorization: Bearer.", "/produtos",
)
SEM_PERMISSAO = exemplo_problema(
    403, "sem-permissao", "Acesso negado", "Apenas administradores podem acessar este recurso.", "/produtos",
)
NAO_ENCONTRADO = exemplo_problema(
    404, "nao-encontrado", "Recurso não encontrado", produtos.NAO_ENCONTRADO, "/produtos/999",
)
CATEGORIA_INATIVA = exemplo_problema(
    409, "conflito", "Conflito com o estado atual", produtos.CATEGORIA_INATIVA, "/produtos",
)
INVALIDO = exemplo_problema(
    422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.", "/produtos",
    erros=[{"campo": "preco", "mensagem": "Deve ser maior que 0."}],
)
SOMENTE_ADMIN = {401: NAO_AUTENTICADO, 403: SEM_PERMISSAO}


@router.post(
    "",
    response_model=ProdutoSaida,
    status_code=status.HTTP_201_CREATED,
    summary="Cria um produto (administrador)",
    responses={**SOMENTE_ADMIN, 409: CATEGORIA_INATIVA, 422: INVALIDO},
)
def criar(dados: ProdutoEntrada, sessao: SessaoBanco) -> Produto:
    return produtos.criar(sessao, dados)


@router.put(
    "/{produto_id}",
    response_model=ProdutoSaida,
    summary="Edita, desativa ou reativa um produto (administrador)",
    description="Substitui os campos do formulário. Vínculos (evento, lutador, facção, cinturão) não enviados são preservados.",
    responses={**SOMENTE_ADMIN, 404: NAO_ENCONTRADO, 409: CATEGORIA_INATIVA, 422: INVALIDO},
)
def atualizar(produto_id: IdNaUrl, dados: ProdutoEntrada, sessao: SessaoBanco) -> Produto:
    return produtos.atualizar(sessao, produto_id, dados)


@router.delete(
    "/{produto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Desativa um produto, sem apagar o registro (administrador)",
    responses={**SOMENTE_ADMIN, 404: NAO_ENCONTRADO},
)
def desativar(produto_id: IdNaUrl, sessao: SessaoBanco) -> Response:
    produtos.desativar(sessao, produto_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
