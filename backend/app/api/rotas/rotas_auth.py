"""Cadastro, login e usuário logado. As rotas só traduzem HTTP; as regras estão no serviço."""

from fastapi import APIRouter, status

from app.api.dependencias import SessaoBanco, UsuarioAtual
from app.core.erros import exemplo_problema
from app.models import Usuario
from app.schemas.auth import LoginEntrada, RegistroEntrada, TokenSaida, UsuarioSaida
from app.servicos import auth

router = APIRouter(prefix="/auth", tags=["autenticação"])


@router.post(
    "/registro",
    response_model=UsuarioSaida,
    status_code=status.HTTP_201_CREATED,
    summary="Cria uma conta de cliente",
    responses={
        409: exemplo_problema(409, "conflito", "Conflito com o estado atual", auth.EMAIL_JA_CADASTRADO,
                              "/auth/registro"),
        422: exemplo_problema(
            422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.",
            "/auth/registro", erros=[{"campo": "senha", "mensagem": "Use pelo menos 8 caracteres."}],
        ),
    },
)
def registro(dados: RegistroEntrada, sessao: SessaoBanco) -> Usuario:
    return auth.registrar(sessao, dados)


@router.post(
    "/login",
    response_model=TokenSaida,
    summary="Autentica e devolve o token JWT",
    responses={
        401: exemplo_problema(401, "nao-autenticado", "Autenticação necessária", auth.LOGIN_INVALIDO,
                              "/auth/login"),
        422: exemplo_problema(
            422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.",
            "/auth/login", erros=[{"campo": "email", "mensagem": "Campo obrigatório."}],
        ),
    },
)
def login(dados: LoginEntrada, sessao: SessaoBanco) -> TokenSaida:
    token, usuario = auth.autenticar(sessao, dados)
    return TokenSaida(access_token=token, usuario=UsuarioSaida.model_validate(usuario))


@router.get(
    "/me",
    response_model=UsuarioSaida,
    summary="Dados do usuário logado",
    responses={
        401: exemplo_problema(401, "nao-autenticado", "Autenticação necessária", auth.TOKEN_INVALIDO,
                              "/auth/me"),
    },
)
def eu(usuario: UsuarioAtual) -> Usuario:
    return usuario
