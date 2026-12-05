"""Perfil do próprio usuário. As rotas só traduzem HTTP; as regras estão no serviço."""

from fastapi import APIRouter, Response, status

from app.api.dependencias import SessaoBanco, UsuarioAtual
from app.core.erros import exemplo_problema
from app.models import Usuario
from app.schemas.auth import UsuarioSaida
from app.schemas.usuario import PerfilEntrada, SenhaEntrada
from app.servicos import usuarios

router = APIRouter(prefix="/usuarios", tags=["perfil"])

_401 = exemplo_problema(401, "nao-autenticado", "Autenticação necessária",
                        "Envie o token no cabeçalho Authorization: Bearer.", "/usuarios/me")


@router.patch(
    "/me",
    response_model=UsuarioSaida,
    summary="Altera o nome do próprio usuário",
    responses={
        401: _401,
        422: exemplo_problema(
            422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.",
            "/usuarios/me", erros=[{"campo": "email", "mensagem": "Campo não permitido."}],
        ),
    },
)
def atualizar_perfil(dados: PerfilEntrada, sessao: SessaoBanco, usuario: UsuarioAtual) -> Usuario:
    return usuarios.atualizar_nome(sessao, usuario, dados)


@router.put(
    "/me/senha",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Troca a senha, mediante a senha atual",
    responses={
        401: _401,
        403: exemplo_problema(403, "sem-permissao", "Acesso negado", usuarios.SENHA_ATUAL_INCORRETA,
                              "/usuarios/me/senha"),
        422: exemplo_problema(
            422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.",
            "/usuarios/me/senha", erros=[{"campo": "senha_nova", "mensagem": "Use pelo menos 8 caracteres."}],
        ),
    },
)
def trocar_senha(dados: SenhaEntrada, sessao: SessaoBanco, usuario: UsuarioAtual) -> Response:
    usuarios.trocar_senha(sessao, usuario, dados)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
