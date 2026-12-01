"""Regras de cadastro, login e identificação do usuário."""

import jwt
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.erros import Conflito, NaoAutenticado
from app.core.seguranca import HASH_FICTICIO, conferir_senha, criar_token, gerar_hash, ler_token
from app.models import Usuario
from app.repositorios import usuarios
from app.schemas.auth import LoginEntrada, RegistroEntrada

EMAIL_JA_CADASTRADO = "E-mail já cadastrado."
LOGIN_INVALIDO = "E-mail ou senha inválidos"
TOKEN_INVALIDO = "Sessão inválida ou expirada. Entre novamente."


def registrar(sessao: Session, dados: RegistroEntrada) -> Usuario:
    if usuarios.buscar_por_email(sessao, dados.email):
        raise Conflito(EMAIL_JA_CADASTRADO)
    try:
        usuario = usuarios.criar(
            sessao,
            nome=dados.nome,
            email=dados.email,
            senha_hash=gerar_hash(dados.senha),
            papel="cliente",  # o cadastro público nunca cria administrador
        )
        sessao.commit()
    except IntegrityError:
        # Dois cadastros ao mesmo tempo passam pela checagem acima; o UNIQUE do banco decide.
        sessao.rollback()
        raise Conflito(EMAIL_JA_CADASTRADO) from None
    return usuario


def autenticar(sessao: Session, dados: LoginEntrada) -> tuple[str, Usuario]:
    """Devolve (token, usuário). A mensagem é a mesma para e-mail inexistente e senha errada."""
    usuario = usuarios.buscar_por_email(sessao, dados.email)
    senha_confere = conferir_senha(dados.senha, usuario.senha_hash if usuario else HASH_FICTICIO)
    if usuario is None or not senha_confere:
        raise NaoAutenticado(LOGIN_INVALIDO)
    return criar_token(usuario.id, usuario.papel), usuario


def usuario_do_token(sessao: Session, token: str) -> Usuario:
    try:
        usuario_id = int(ler_token(token)["sub"])
    except (jwt.InvalidTokenError, ValueError):
        raise NaoAutenticado(TOKEN_INVALIDO) from None
    # Conferido no banco: um usuário apagado não continua entrando com um token antigo.
    usuario = usuarios.buscar_por_id(sessao, usuario_id)
    if usuario is None:
        raise NaoAutenticado(TOKEN_INVALIDO)
    return usuario
