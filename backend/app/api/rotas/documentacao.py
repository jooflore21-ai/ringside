"""Exemplos de erro do Swagger usados pelas rotas do tema."""

from app.core.erros import exemplo_problema

_NAO_AUTENTICADO = exemplo_problema(
    401, "nao-autenticado", "Autenticação necessária",
    "Envie o token no cabeçalho Authorization: Bearer.", "/lutadores",
)
_SEM_PERMISSAO = exemplo_problema(
    403, "sem-permissao", "Acesso negado", "Apenas administradores podem acessar este recurso.", "/lutadores",
)
SOMENTE_ADMIN = {401: _NAO_AUTENTICADO, 403: _SEM_PERMISSAO}


def nao_encontrado(mensagem: str, caminho: str) -> dict:
    return exemplo_problema(404, "nao-encontrado", "Recurso não encontrado", mensagem, caminho)


def conflito(mensagem: str, caminho: str) -> dict:
    return exemplo_problema(409, "conflito", "Conflito com o estado atual", mensagem, caminho)


def invalido(caminho: str, campo: str, mensagem: str) -> dict:
    return exemplo_problema(
        422, "validacao", "Dados inválidos", "Um ou mais campos não passaram na validação.", caminho,
        erros=[{"campo": campo, "mensagem": mensagem}],
    )
