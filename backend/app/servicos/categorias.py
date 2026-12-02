"""Regras das categorias: nome único e desativação sem apagar registros."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.erros import Conflito, NaoEncontrado
from app.models import Categoria
from app.repositorios import categorias
from app.schemas.categoria import CategoriaEntrada

NOME_JA_CADASTRADO = "Já existe uma categoria com esse nome."
NAO_ENCONTRADA = "Categoria não encontrada."
TEM_PRODUTOS_ATIVOS = "Desative ou mova os produtos ativos desta categoria antes de desativá-la."


def listar_ativas(sessao: Session) -> list[Categoria]:
    return categorias.listar(sessao, somente_ativas=True)


def listar_todas(sessao: Session) -> list[Categoria]:
    return categorias.listar(sessao, somente_ativas=False)


def obter(sessao: Session, categoria_id: int) -> Categoria:
    categoria = categorias.buscar_por_id(sessao, categoria_id)
    if categoria is None:
        raise NaoEncontrado(NAO_ENCONTRADA)
    return categoria


def _confere_nome_livre(sessao: Session, nome: str, ignorar_id: int | None = None) -> None:
    if categorias.buscar_por_nome(sessao, nome, ignorar_id=ignorar_id):
        raise Conflito(NOME_JA_CADASTRADO)


def _confere_pode_desativar(sessao: Session, categoria: Categoria) -> None:
    if categorias.contar_produtos_ativos(sessao, categoria.id):
        raise Conflito(TEM_PRODUTOS_ATIVOS)


def criar(sessao: Session, dados: CategoriaEntrada) -> Categoria:
    _confere_nome_livre(sessao, dados.nome)
    try:
        categoria = categorias.criar(sessao, nome=dados.nome, ativo=dados.ativo)
        sessao.commit()
    except IntegrityError:
        # Duas criações ao mesmo tempo passam pela checagem acima; o UNIQUE do banco decide.
        sessao.rollback()
        raise Conflito(NOME_JA_CADASTRADO) from None
    return categoria


def atualizar(sessao: Session, categoria_id: int, dados: CategoriaEntrada) -> Categoria:
    categoria = obter(sessao, categoria_id)
    _confere_nome_livre(sessao, dados.nome, ignorar_id=categoria.id)
    if categoria.ativo and not dados.ativo:
        _confere_pode_desativar(sessao, categoria)
    categoria.nome = dados.nome
    categoria.ativo = dados.ativo
    try:
        sessao.commit()
    except IntegrityError:
        sessao.rollback()
        raise Conflito(NOME_JA_CADASTRADO) from None
    return categoria


def desativar(sessao: Session, categoria_id: int) -> None:
    categoria = obter(sessao, categoria_id)
    if categoria.ativo:
        _confere_pode_desativar(sessao, categoria)
        categoria.ativo = False
        sessao.commit()
