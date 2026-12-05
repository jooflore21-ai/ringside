"""Preparação dos testes: um banco PostgreSQL só para eles, criado pelas migrations.

O banco de testes tem o nome do banco da aplicação com o sufixo "_teste".
As tabelas são esvaziadas antes de cada teste; o banco da loja nunca é tocado.
"""

import os
import secrets
from decimal import Decimal
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

# --- Ambiente ---------------------------------------------------------------
# Precisa vir antes de importar a aplicação, que lê as variáveis ao ser importada.
_url_original = make_url(os.environ["DATABASE_URL"])
_nome_teste = _url_original.database
if not _nome_teste.endswith("_teste"):
    _nome_teste = f"{_nome_teste}_teste"
URL_TESTE = _url_original.set(database=_nome_teste)

os.environ["DATABASE_URL"] = URL_TESTE.render_as_string(hide_password=False)
# Valores gerados a cada execução: nenhum segredo escrito no código.
os.environ.setdefault("JWT_SECRET", secrets.token_urlsafe(48))
os.environ.setdefault("ADMIN_EMAIL", "booker@ringside.local")
os.environ.setdefault("ADMIN_SENHA", secrets.token_urlsafe(16))

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.seguranca import criar_token, gerar_hash  # noqa: E402
from app.db.sessao import SessaoLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base, Categoria, ItemPedido, Pedido, Produto, Usuario  # noqa: E402

PASTA_BACKEND = Path(__file__).resolve().parent.parent


def _criar_banco_se_faltar() -> None:
    servidor = create_engine(_url_original, isolation_level="AUTOCOMMIT")
    with servidor.connect() as conexao:
        existe = conexao.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :nome"), {"nome": _nome_teste}
        )
        if not existe:
            conexao.execute(text(f'CREATE DATABASE "{_nome_teste}"'))
    servidor.dispose()


@pytest.fixture(scope="session", autouse=True)
def banco():
    _criar_banco_se_faltar()
    configuracao = Config(str(PASTA_BACKEND / "alembic.ini"))
    configuracao.set_main_option("script_location", str(PASTA_BACKEND / "alembic"))
    command.upgrade(configuracao, "head")
    yield
    engine.dispose()


@pytest.fixture(autouse=True)
def tabelas_vazias(banco):
    nomes = ", ".join(f'"{tabela.name}"' for tabela in Base.metadata.sorted_tables)
    with engine.begin() as conexao:
        conexao.execute(text(f"TRUNCATE TABLE {nomes} RESTART IDENTITY CASCADE"))


@pytest.fixture
def cliente() -> TestClient:
    return TestClient(app)


@pytest.fixture
def sessao():
    with SessaoLocal() as sessao:
        yield sessao


@pytest.fixture
def senha() -> str:
    return secrets.token_urlsafe(12)


@pytest.fixture
def criar_usuario(sessao, senha):
    """Grava um usuário direto no banco (o cadastro público não cria administrador)."""

    def _criar(papel: str = "cliente", email: str | None = None) -> Usuario:
        usuario = Usuario(
            nome=f"Teste {papel}",
            email=email or f"{papel}@exemplo.com",
            senha_hash=gerar_hash(senha),
            papel=papel,
        )
        sessao.add(usuario)
        sessao.commit()
        return usuario

    return _criar


def _cabecalho(usuario: Usuario) -> dict:
    return {"Authorization": f"Bearer {criar_token(usuario.id, usuario.papel)}"}


@pytest.fixture
def cabecalho_admin(criar_usuario) -> dict:
    return _cabecalho(criar_usuario("admin"))


@pytest.fixture
def cabecalho_cliente(criar_usuario) -> dict:
    return _cabecalho(criar_usuario("cliente"))


@pytest.fixture
def criar_categoria(sessao):
    def _criar(nome: str = "Camisetas", ativo: bool = True) -> Categoria:
        categoria = Categoria(nome=nome, ativo=ativo)
        sessao.add(categoria)
        sessao.commit()
        return categoria

    return _criar


@pytest.fixture
def criar_produto(sessao):
    def _criar(categoria: Categoria, nome: str = "Camiseta", ativo: bool = True, **campos) -> Produto:
        dados = {"preco": "49.90", "estoque": 5, **campos}
        produto = Produto(nome=nome, categoria_id=categoria.id, ativo=ativo, **dados)
        sessao.add(produto)
        sessao.commit()
        return produto

    return _criar


@pytest.fixture
def cabecalho_de():
    """Cabeçalho de autenticação de um usuário já criado."""
    return _cabecalho


@pytest.fixture
def criar_pedido(sessao):
    """Grava um pedido direto no banco (sem passar pela compra): `itens` = [(produto, quantidade)]."""

    def _criar(usuario: Usuario, itens: list, status: str = "aguardando_pagamento", **campos) -> Pedido:
        total = sum((Decimal(str(p.preco)) * q for p, q in itens), Decimal(0))
        pedido = Pedido(
            usuario_id=usuario.id, status=status, valor_total=total,
            itens=[ItemPedido(produto=p, quantidade=q, preco_unitario=p.preco) for p, q in itens],
            **campos,
        )
        sessao.add(pedido)
        sessao.commit()
        return pedido

    return _criar
