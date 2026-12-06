"""Regras iguais para as entidades do tema: nome único e busca limpa."""

from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.erros import Conflito
from app.repositorios import comum


def termo(busca: str | None) -> str | None:
    # O caractere nulo não existe em texto do PostgreSQL; some da busca em vez de virar erro 500.
    return (busca or "").replace("\x00", "").strip() or None


def confere_nome_livre(sessao: Session, modelo, coluna, nome: str, mensagem: str, ignorar_id=None) -> None:
    if comum.existe_nome(sessao, modelo, coluna, nome, ignorar_id=ignorar_id):
        raise Conflito(mensagem)


@contextmanager
def gravando(sessao: Session, mensagem_repetido: str):
    """Confirma o que for feito no bloco. Se dois gravarem o mesmo nome juntos, o UNIQUE decide."""
    try:
        yield
        sessao.commit()
    except IntegrityError:
        sessao.rollback()
        raise Conflito(mensagem_repetido) from None
