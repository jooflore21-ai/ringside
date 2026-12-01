"""Quem pode acessar o quê (CA-08 a CA-10)."""

import secrets
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.api.dependencias import exige_admin
from app.core.config import obter_settings
from app.core.erros import registrar_handlers
from app.core.seguranca import criar_token


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def token_forjado(chave: str | None = None, **payload) -> str:
    s = obter_settings()
    return jwt.encode(payload, chave or s.jwt_secret, algorithm=s.jwt_algoritmo)


def daqui_a(minutos: int) -> datetime:
    return datetime.now(timezone.utc) + timedelta(minutes=minutos)


def test_ca08_token_valido_devolve_o_usuario(cliente, criar_usuario):
    usuario = criar_usuario()

    resposta = cliente.get("/auth/me", headers=bearer(criar_token(usuario.id, usuario.papel)))

    assert resposta.status_code == 200
    assert resposta.json()["email"] == "cliente@exemplo.com"
    assert "senha_hash" not in resposta.json()


@pytest.mark.parametrize("cabecalhos", [{}, {"Authorization": "Basic abc"}, bearer("nao-e-um-token")])
def test_ca08_sem_token_ou_com_lixo_responde_401(cliente, cabecalhos):
    resposta = cliente.get("/auth/me", headers=cabecalhos)

    assert resposta.status_code == 401
    assert resposta.headers["content-type"] == "application/problem+json"
    assert resposta.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "defeito",
    ["vencido", "outra_chave", "sem_validade", "sem_dono", "dono_que_nao_e_numero"],
)
def test_ca08_token_defeituoso_responde_401(cliente, criar_usuario, defeito):
    usuario = criar_usuario()
    sub = str(usuario.id)
    tokens = {
        "vencido": token_forjado(sub=sub, exp=daqui_a(-1)),
        "outra_chave": token_forjado(chave=secrets.token_urlsafe(48), sub=sub, exp=daqui_a(5)),
        "sem_validade": token_forjado(sub=sub),
        "sem_dono": token_forjado(exp=daqui_a(5)),
        "dono_que_nao_e_numero": token_forjado(sub="abc", exp=daqui_a(5)),
    }

    assert cliente.get("/auth/me", headers=bearer(tokens[defeito])).status_code == 401


def test_ca08_usuario_apagado_nao_entra_com_token_antigo(cliente, criar_usuario, sessao):
    usuario = criar_usuario()
    token = criar_token(usuario.id, usuario.papel)
    sessao.delete(usuario)
    sessao.commit()

    assert cliente.get("/auth/me", headers=bearer(token)).status_code == 401


@pytest.fixture
def cliente_rota_admin() -> TestClient:
    """A fase 1 ainda não tem rota de administrador: o teste monta a sua para provar a dependência."""
    app = FastAPI()
    registrar_handlers(app)

    @app.get("/so-admin", dependencies=[Depends(exige_admin)])
    def so_admin() -> dict:
        return {"ok": True}

    return TestClient(app)


def test_ca09_sem_token_responde_401(cliente_rota_admin):
    assert cliente_rota_admin.get("/so-admin").status_code == 401


def test_ca09_cliente_recebe_403(cliente_rota_admin, criar_usuario):
    usuario = criar_usuario("cliente")

    resposta = cliente_rota_admin.get("/so-admin", headers=bearer(criar_token(usuario.id, "cliente")))

    assert resposta.status_code == 403
    assert resposta.json()["type"] == "/erros/sem-permissao"


def test_ca09_administrador_acessa(cliente_rota_admin, criar_usuario):
    usuario = criar_usuario("admin")

    resposta = cliente_rota_admin.get("/so-admin", headers=bearer(criar_token(usuario.id, "admin")))

    assert resposta.status_code == 200


def test_ca09_vale_o_papel_do_banco_e_nao_o_do_token(cliente_rota_admin, criar_usuario):
    usuario = criar_usuario("cliente")

    resposta = cliente_rota_admin.get("/so-admin", headers=bearer(criar_token(usuario.id, "admin")))

    assert resposta.status_code == 403


def test_ca10_swagger_tem_bearer_e_exemplos(cliente):
    doc = cliente.get("/openapi.json").json()

    assert doc["components"]["securitySchemes"]["HTTPBearer"]["scheme"] == "bearer"
    assert doc["paths"]["/auth/me"]["get"]["security"] == [{"HTTPBearer": []}]
    for entrada in ("RegistroEntrada", "LoginEntrada"):
        assert doc["components"]["schemas"][entrada]["examples"]
    assert doc["components"]["schemas"]["UsuarioSaida"]["examples"]
    assert "application/problem+json" in doc["paths"]["/auth/login"]["post"]["responses"]["401"]["content"]
