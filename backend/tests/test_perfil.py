"""Perfil do próprio usuário: nome e senha (spec 005, REQ-006)."""

import pytest

from app.models import Usuario


@pytest.fixture
def usuario(criar_usuario):
    return criar_usuario("cliente", "ana@exemplo.com")


def test_altera_o_nome(cliente, cabecalho_de, sessao, usuario):
    r = cliente.patch("/usuarios/me", json={"nome": "  Ana Souza Lima  "}, headers=cabecalho_de(usuario))

    assert r.status_code == 200
    assert r.json()["nome"] == "Ana Souza Lima"
    assert r.json()["email"] == "ana@exemplo.com"
    sessao.expire_all()
    assert sessao.get(Usuario, usuario.id).nome == "Ana Souza Lima"


@pytest.mark.parametrize(
    "corpo",
    [
        {"nome": "A"},
        {"nome": "   "},
        {"nome": "x" * 121},
        {},
        {"nome": "Ana", "email": "outro@exemplo.com"},
        {"nome": "Ana", "papel": "admin"},
    ],
)
def test_corpo_invalido_da_422(cliente, cabecalho_de, sessao, usuario, corpo):
    r = cliente.patch("/usuarios/me", json=corpo, headers=cabecalho_de(usuario))

    assert r.status_code == 422
    sessao.expire_all()
    assert sessao.get(Usuario, usuario.id).papel == "cliente"
    assert sessao.get(Usuario, usuario.id).email == "ana@exemplo.com"


def test_perfil_exige_login(cliente):
    assert cliente.patch("/usuarios/me", json={"nome": "Ana"}).status_code == 401
    assert cliente.put("/usuarios/me/senha", json={"senha_atual": "x", "senha_nova": "y" * 8}).status_code == 401


def test_troca_a_senha_e_a_antiga_deixa_de_valer(cliente, cabecalho_de, usuario, senha):
    nova = senha + "-nova"

    r = cliente.put("/usuarios/me/senha", json={"senha_atual": senha, "senha_nova": nova},
                    headers=cabecalho_de(usuario))

    assert r.status_code == 204
    assert cliente.post("/auth/login", json={"email": "ana@exemplo.com", "senha": nova}).status_code == 200
    assert cliente.post("/auth/login", json={"email": "ana@exemplo.com", "senha": senha}).status_code == 401


def test_senha_atual_errada_da_403_e_nao_troca(cliente, cabecalho_de, usuario, senha):
    r = cliente.put("/usuarios/me/senha", json={"senha_atual": "errada-errada", "senha_nova": "outra-senha-forte"},
                    headers=cabecalho_de(usuario))

    assert r.status_code == 403
    assert cliente.post("/auth/login", json={"email": "ana@exemplo.com", "senha": senha}).status_code == 200


@pytest.mark.parametrize("nova", ["curta", "x" * 73])
def test_senha_nova_fora_das_regras_da_422(cliente, cabecalho_de, usuario, senha, nova):
    r = cliente.put("/usuarios/me/senha", json={"senha_atual": senha, "senha_nova": nova},
                    headers=cabecalho_de(usuario))

    assert r.status_code == 422


def test_senha_nova_igual_a_atual_da_422(cliente, cabecalho_de, usuario, senha):
    r = cliente.put("/usuarios/me/senha", json={"senha_atual": senha, "senha_nova": senha},
                    headers=cabecalho_de(usuario))

    assert r.status_code == 422
    assert r.json()["erros"][0]["campo"] == "senha_nova"
