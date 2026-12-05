"""Dependências de autenticação e autorização usadas pelas rotas."""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.erros import NaoAutenticado, SemPermissao
from app.db.sessao import obter_sessao
from app.models import Usuario
from app.servicos import auth

# auto_error=False: sem token, o padrão do HTTPBearer seria 403. O correto é 401,
# no mesmo formato Problem Details dos demais erros.
esquema_bearer = HTTPBearer(
    auto_error=False,
    description="Cole apenas o valor de `access_token` devolvido por `POST /auth/login`.",
)

SessaoBanco = Annotated[Session, Depends(obter_sessao)]


def usuario_atual(
    sessao: SessaoBanco,
    credenciais: Annotated[HTTPAuthorizationCredentials | None, Depends(esquema_bearer)],
) -> Usuario:
    """401 se o token faltar, for inválido, estiver vencido ou o usuário não existir mais."""
    if credenciais is None:
        raise NaoAutenticado("Envie o token no cabeçalho Authorization: Bearer.")
    return auth.usuario_do_token(sessao, credenciais.credentials)


UsuarioAtual = Annotated[Usuario, Depends(usuario_atual)]


def exige_admin(usuario: UsuarioAtual) -> Usuario:
    """403 para quem está logado mas não é administrador. O papel vem do banco, não do token."""
    if usuario.papel != "admin":
        raise SemPermissao("Apenas administradores podem acessar este recurso.")
    return usuario


def exige_cliente(usuario: UsuarioAtual) -> Usuario:
    """403 para quem não é cliente (ex.: administrador). Só cliente compra e pede cancelamento."""
    if usuario.papel != "cliente":
        raise SemPermissao("Apenas clientes podem fazer isto.")
    return usuario


ClienteAtual = Annotated[Usuario, Depends(exige_cliente)]
