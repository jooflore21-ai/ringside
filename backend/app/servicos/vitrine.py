"""Regras da vitrine pública: só o que está ativo, e 404 para o que não pode ser visto."""

from sqlalchemy.orm import Session

from app.core.erros import NaoEncontrado
from app.models import Produto
from app.repositorios import produtos

NAO_ENCONTRADO = "Produto não encontrado."


def listar(
    sessao: Session, *, busca: str | None, categoria_id: int | None, pagina: int, tamanho: int,
) -> tuple[list[Produto], int]:
    # O caractere nulo não existe em texto do PostgreSQL; some da busca em vez de virar erro 500.
    termo = (busca or "").replace("\x00", "").strip()
    return produtos.listar_vitrine(
        sessao, busca=termo or None, categoria_id=categoria_id, pagina=pagina, tamanho=tamanho,
    )


def obter(sessao: Session, produto_id: int) -> Produto:
    produto = produtos.buscar_visivel(sessao, produto_id)
    if produto is None:
        # Inexistente, inativo ou de categoria inativa: para quem vê a loja, é tudo "não existe".
        raise NaoEncontrado(NAO_ENCONTRADO)
    return produto
