"""POST /auth/registro (CA-01 a CA-04 de docs/specs/001-autenticacao)."""

import pytest
from sqlalchemy import func, select

from app.models import Usuario
from app.repositorios import usuarios


def dados(**troca) -> dict:
    corpo = {"nome": "Ana Souza", "email": "ana@exemplo.com", "senha": "senha-de-teste"}
    corpo.update(troca)
    return corpo


def total_de_usuarios(sessao) -> int:
    return sessao.scalar(select(func.count()).select_from(Usuario))


def test_ca01_cria_cliente_com_hash_bcrypt_sem_devolver_senha(cliente, sessao):
    resposta = cliente.post("/auth/registro", json=dados(nome="  Ana Souza  ", email="Ana@Exemplo.COM"))

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert set(corpo) == {"id", "nome", "email", "papel", "criado_em"}
    assert corpo["nome"] == "Ana Souza"
    assert corpo["email"] == "ana@exemplo.com"
    assert corpo["papel"] == "cliente"
    gravado = sessao.get(Usuario, corpo["id"])
    assert gravado.senha_hash.startswith("$2b$")
    assert "senha-de-teste" not in gravado.senha_hash


@pytest.mark.parametrize("campo, valor", [("papel", "admin"), ("id", 99)])
def test_ca02_recusa_campo_desconhecido_e_nao_cria_usuario(cliente, sessao, campo, valor):
    resposta = cliente.post("/auth/registro", json=dados(**{campo: valor}))

    assert resposta.status_code == 422
    assert resposta.json()["erros"] == [{"campo": campo, "mensagem": "Campo não permitido."}]
    assert total_de_usuarios(sessao) == 0


def test_ca03_email_repetido_em_maiusculas_responde_409(cliente, sessao):
    assert cliente.post("/auth/registro", json=dados()).status_code == 201

    resposta = cliente.post("/auth/registro", json=dados(email="ANA@EXEMPLO.COM"))

    assert resposta.status_code == 409
    assert resposta.headers["content-type"] == "application/problem+json"
    assert resposta.json()["detail"] == "E-mail já cadastrado."
    assert total_de_usuarios(sessao) == 1


def test_ca03_corrida_entre_dois_cadastros_vira_409_e_nao_500(cliente, sessao, monkeypatch):
    assert cliente.post("/auth/registro", json=dados()).status_code == 201
    # Simula a segunda requisição, que consultou antes de a primeira gravar.
    monkeypatch.setattr(usuarios, "buscar_por_email", lambda *_: None)

    resposta = cliente.post("/auth/registro", json=dados())

    assert resposta.status_code == 409
    assert total_de_usuarios(sessao) == 1


@pytest.mark.parametrize(
    "troca, campo, mensagem",
    [
        ({"nome": "A"}, "nome", "Use pelo menos 2 caracteres."),
        ({"nome": "   A   "}, "nome", "Use pelo menos 2 caracteres."),
        ({"nome": "A" * 121}, "nome", "Use no máximo 120 caracteres."),
        ({"nome": "Ana\u0000"}, "nome", "Há um caractere não permitido."),
        ({"email": "sem-arroba"}, "email", "Informe um e-mail válido."),
        ({"senha": "1234567"}, "senha", "Use pelo menos 8 caracteres."),
        ({"senha": "a" * 73}, "senha", "Use no máximo 72 caracteres."),
        # 40 caracteres, mas 80 bytes: o bcrypt ignoraria o final.
        ({"senha": "é" * 40}, "senha", "Senha longa demais: o limite é de 72 bytes, e letras acentuadas ocupam 2."),
    ],
)
def test_ca04_dados_invalidos_apontam_o_campo_em_portugues(cliente, sessao, troca, campo, mensagem):
    resposta = cliente.post("/auth/registro", json=dados(**troca))

    assert resposta.status_code == 422
    assert resposta.json()["erros"] == [{"campo": campo, "mensagem": mensagem}]
    assert total_de_usuarios(sessao) == 0


def test_ca04_campos_obrigatorios(cliente):
    resposta = cliente.post("/auth/registro", json={})

    assert resposta.status_code == 422
    assert {e["campo"] for e in resposta.json()["erros"]} == {"nome", "email", "senha"}


@pytest.mark.parametrize("senha_no_limite", ["a" * 8, "a" * 72, "é" * 36])
def test_ca04_senha_nos_limites_e_aceita(cliente, senha_no_limite):
    assert cliente.post("/auth/registro", json=dados(senha=senha_no_limite)).status_code == 201
