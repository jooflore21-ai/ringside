"""Categorias. As rotas só traduzem HTTP; as regras estão em servicos/categorias.py."""

from fastapi import APIRouter, Depends, Response, status

from app.api.dependencias import SessaoBanco, exige_admin
from app.core.erros import exemplo_problema
from app.models import Categoria
from app.schemas.categoria import CategoriaEntrada, CategoriaSaida
from app.schemas.comum import IdNaUrl
from app.servicos import categorias

router = APIRouter(prefix="/categorias", tags=["categorias"])

_NAO_AUTENTICADO = exemplo_problema(
    401, "nao-autenticado", "Autenticação necessária",
    "Envie o token no cabeçalho Authorization: Bearer.", "/categorias",
)
_SEM_PERMISSAO = exemplo_problema(
    403, "sem-permissao", "Acesso negado", "Apenas administradores podem acessar este recurso.", "/categorias",
)
_NAO_ENCONTRADA = exemplo_problema(
    404, "nao-encontrado", "Recurso não encontrado", categorias.NAO_ENCONTRADA, "/categorias/999",
)
_NOME_REPETIDO = exemplo_problema(
    409, "conflito", "Conflito com o estado atual", categorias.NOME_JA_CADASTRADO, "/categorias",
)
_COM_PRODUTOS = exemplo_problema(
    409, "conflito", "Conflito com o estado atual", categorias.TEM_PRODUTOS_ATIVOS, "/categorias/1",
)
_INVALIDA = exemplo_problema(
    422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.", "/categorias",
    erros=[{"campo": "nome", "mensagem": "Use pelo menos 2 caracteres."}],
)
_SOMENTE_ADMIN = {401: _NAO_AUTENTICADO, 403: _SEM_PERMISSAO}


@router.get("", response_model=list[CategoriaSaida], summary="Lista as categorias ativas")
def listar(sessao: SessaoBanco) -> list[Categoria]:
    return categorias.listar_ativas(sessao)


@router.post(
    "",
    response_model=CategoriaSaida,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(exige_admin)],
    summary="Cria uma categoria (administrador)",
    responses={**_SOMENTE_ADMIN, 409: _NOME_REPETIDO, 422: _INVALIDA},
)
def criar(dados: CategoriaEntrada, sessao: SessaoBanco) -> Categoria:
    return categorias.criar(sessao, dados)


@router.put(
    "/{categoria_id}",
    response_model=CategoriaSaida,
    dependencies=[Depends(exige_admin)],
    summary="Edita, desativa ou reativa uma categoria (administrador)",
    responses={**_SOMENTE_ADMIN, 404: _NAO_ENCONTRADA, 409: _COM_PRODUTOS, 422: _INVALIDA},
)
def atualizar(categoria_id: IdNaUrl, dados: CategoriaEntrada, sessao: SessaoBanco) -> Categoria:
    return categorias.atualizar(sessao, categoria_id, dados)


@router.delete(
    "/{categoria_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(exige_admin)],
    summary="Desativa uma categoria, sem apagar o registro (administrador)",
    responses={**_SOMENTE_ADMIN, 404: _NAO_ENCONTRADA, 409: _COM_PRODUTOS},
)
def desativar(categoria_id: IdNaUrl, sessao: SessaoBanco) -> Response:
    categorias.desativar(sessao, categoria_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
