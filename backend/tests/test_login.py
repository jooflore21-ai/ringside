"""POST /auth/login (CA-05 a CA-07)."""

from app import seed
from app.core.config import obter_settings
from app.core.seguranca import ler_token


def entrar(cliente, email: str, senha: str):
    return cliente.post("/auth/login", json={"email": email, "senha": senha})


def test_ca05_login_correto_devolve_token_e_usuario(cliente, criar_usuario, senha):
    usuario = criar_usuario()

    resposta = entrar(cliente, "  CLIENTE@exemplo.com ", senha)

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["token_type"] == "bearer"
    assert corpo["usuario"]["email"] == "cliente@exemplo.com"
    assert "senha_hash" not in corpo["usuario"]
    payload = ler_token(corpo["access_token"])
    assert payload["sub"] == str(usuario.id)
    assert payload["exp"] - payload["iat"] == obter_settings().jwt_expira_minutos * 60


def test_ca05_cadastro_seguido_de_login(cliente):
    conta = {"email": "nova@exemplo.com", "senha": "senha-de-teste"}
    cliente.post("/auth/registro", json={"nome": "Nova", **conta})

    assert cliente.post("/auth/login", json=conta).status_code == 200


def test_ca06_senha_errada_e_email_inexistente_tem_a_mesma_resposta(cliente, criar_usuario):
    criar_usuario()

    senha_errada = entrar(cliente, "cliente@exemplo.com", "senha-errada")
    sem_conta = entrar(cliente, "ninguem@exemplo.com", "senha-errada")

    assert senha_errada.status_code == sem_conta.status_code == 401
    assert senha_errada.json() == sem_conta.json()
    assert senha_errada.json()["detail"] == "E-mail ou senha inválidos"
    assert senha_errada.headers["www-authenticate"] == "Bearer"


def test_ca06_senha_que_so_difere_depois_de_72_bytes_nao_e_aceita(cliente):
    base = "a" * 72
    cliente.post("/auth/registro", json={"nome": "Limite", "email": "limite@exemplo.com", "senha": base})

    assert entrar(cliente, "limite@exemplo.com", base + "x").status_code == 422


def test_ca07_administrador_do_seed_entra_com_dominio_local(cliente, monkeypatch):
    s = obter_settings()
    monkeypatch.setattr(s, "admin_email", "Booker@Ringside.LOCAL")
    seed.executar()
    seed.executar()  # rodar de novo não duplica nem quebra

    resposta = entrar(cliente, "booker@ringside.local", s.admin_senha)

    assert resposta.status_code == 200
    assert resposta.json()["usuario"]["papel"] == "admin"
    cabecalho = {"Authorization": f"Bearer {resposta.json()['access_token']}"}
    assert cliente.get("/auth/me", headers=cabecalho).status_code == 200
