"""Acesso aos dados de usuário. Sem regra de negócio e sem commit: a transação é do serviço."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Usuario


def buscar_por_email(sessao: Session, email: str) -> Usuario | None:
    return sessao.scalar(select(Usuario).where(Usuario.email == email))


def buscar_por_id(sessao: Session, usuario_id: int) -> Usuario | None:
    return sessao.get(Usuario, usuario_id)


def criar(sessao: Session, *, nome: str, email: str, senha_hash: str, papel: str) -> Usuario:
    usuario = Usuario(nome=nome, email=email, senha_hash=senha_hash, papel=papel)
    sessao.add(usuario)
    sessao.flush()  # envia o INSERT agora, para o UNIQUE do e-mail já ser conferido
    return usuario
