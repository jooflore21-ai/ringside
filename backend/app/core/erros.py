"""Erros de domínio e handlers centralizados no formato Problem Details (RFC 9457).

O service lança uma exceção com nome; o handler traduz para HTTP.
Nenhuma rota precisa de try/except.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

log = logging.getLogger("ringside")


class ErroDominio(Exception):
    status = 400
    tipo = "erro-de-dominio"
    titulo = "Erro de domínio"

    def __init__(self, detalhe: str):
        super().__init__(detalhe)
        self.detalhe = detalhe

    def extras(self) -> dict:
        """Campos a mais do Problem Details (ex.: `erros` nas validações)."""
        return {}


class NaoEncontrado(ErroDominio):
    status, tipo, titulo = 404, "nao-encontrado", "Recurso não encontrado"


class Conflito(ErroDominio):
    status, tipo, titulo = 409, "conflito", "Conflito com o estado atual"


class EstoqueInsuficiente(Conflito):
    """Pedido que não pode ser atendido. `itens` diz, um a um, o que faltou."""

    tipo, titulo = "estoque-insuficiente", "Estoque insuficiente"

    def __init__(self, detalhe: str, itens: list[dict] | None = None):
        super().__init__(detalhe)
        self.itens = itens or []

    def extras(self) -> dict:
        return {"itens": self.itens} if self.itens else {}


class TransicaoInvalida(Conflito):
    """Mudança de status fora do ciclo do pedido. Diz de onde está e para onde pode ir."""

    tipo, titulo = "transicao-invalida", "Transição de status inválida"

    def __init__(self, detalhe: str, status_atual: str, permitidos: list[str]):
        super().__init__(detalhe)
        self.status_atual, self.permitidos = status_atual, permitidos

    def extras(self) -> dict:
        return {"status_atual": self.status_atual, "permitidos": self.permitidos}


class DadoInvalido(ErroDominio):
    """Regra que só o serviço consegue conferir (ex.: a categoria existe?), apontando o campo."""

    status, tipo, titulo = 422, "validacao", "Dados inválidos"

    def __init__(self, campo: str, mensagem: str):
        super().__init__("Um ou mais campos não passaram na validação.")
        self.campo, self.mensagem = campo, mensagem

    def extras(self) -> dict:
        return {"erros": [{"campo": self.campo, "mensagem": self.mensagem}]}


class NaoAutenticado(ErroDominio):
    status, tipo, titulo = 401, "nao-autenticado", "Autenticação necessária"


class SemPermissao(ErroDominio):
    status, tipo, titulo = 403, "sem-permissao", "Acesso negado"


def _corpo(status: int, tipo: str, titulo: str, detalhe, instancia: str, **extra) -> dict:
    return {
        "type": f"/erros/{tipo}",
        "title": titulo,
        "status": status,
        "detail": detalhe,
        "instance": instancia,
        **extra,
    }


def exemplo_problema(status: int, tipo: str, titulo: str, detalhe: str, instancia: str, **extra) -> dict:
    """Exemplo de resposta de erro para o Swagger (parâmetro `responses` das rotas)."""
    corpo = _corpo(status, tipo, titulo, detalhe, instancia, **extra)
    return {"description": titulo, "content": {"application/problem+json": {"example": corpo}}}


# Mensagens do Pydantic em português; {chaves} vêm do contexto do erro.
_MENSAGENS = {
    "missing": "Campo obrigatório.",
    "extra_forbidden": "Campo não permitido.",
    "string_type": "Deve ser um texto.",
    "string_too_short": "Use pelo menos {min_length} caracteres.",
    "string_too_long": "Use no máximo {max_length} caracteres.",
    "json_invalid": "O corpo da requisição não é um JSON válido.",
    "model_attributes_type": "Envie um objeto JSON.",
    "too_short": "Envie pelo menos {min_length} item.",
    "too_long": "Envie no máximo {max_length} itens.",
    "list_type": "Envie uma lista.",
    "greater_than": "Deve ser maior que {gt}.",
    "greater_than_equal": "Deve ser maior ou igual a {ge}.",
    "less_than_equal": "Deve ser menor ou igual a {le}.",
    "int_type": "Informe um número inteiro.",
    "int_parsing": "Informe um número inteiro.",
    "int_from_float": "Informe um número inteiro.",
    "decimal_type": "Informe um número.",
    "decimal_parsing": "Informe um número válido.",
    "decimal_max_places": "Use no máximo {decimal_places} casas decimais.",
    "decimal_max_digits": "Número grande demais.",
    "decimal_whole_digits": "Número grande demais.",
    "finite_number": "Informe um número válido.",
    "bool_type": "Deve ser verdadeiro ou falso.",
    "bool_parsing": "Deve ser verdadeiro ou falso.",
    "literal_error": "Valor inválido. Use {expected}.",
    "timezone_aware": "Informe a data com o fuso horário (ex.: -03:00).",
    "datetime_type": "Informe uma data e hora válidas.",
    "datetime_parsing": "Informe uma data e hora válidas.",
    "datetime_from_date_parsing": "Informe uma data e hora válidas.",
}


def _mensagem(erro: dict) -> str:
    modelo = _MENSAGENS.get(erro["type"])
    if modelo:
        contexto = dict(erro.get("ctx", {}))
        if "expected" in contexto:
            contexto["expected"] = contexto["expected"].replace(" or ", " ou ")
        return modelo.format(**contexto)
    texto = erro["msg"]
    if texto.startswith("value is not a valid email address"):
        return "Informe um e-mail válido."
    # Validadores próprios já escrevem em português; o Pydantic só acrescenta este prefixo.
    return texto.removeprefix("Value error, ")


def _problema(request: Request, status: int, tipo: str, titulo: str, detalhe, **extra):
    corpo = _corpo(status, tipo, titulo, detalhe, request.url.path, **extra)
    headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None
    return JSONResponse(corpo, status_code=status, media_type="application/problem+json", headers=headers)


def registrar_handlers(app: FastAPI) -> None:
    @app.exception_handler(ErroDominio)
    async def _dominio(request: Request, exc: ErroDominio):
        return _problema(request, exc.status, exc.tipo, exc.titulo, exc.detalhe, **exc.extras())

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException):
        # Rota inexistente (404), método errado (405) etc. no mesmo formato dos demais erros.
        return _problema(request, exc.status_code, f"http-{exc.status_code}", str(exc.detail), str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def _validacao(request: Request, exc: RequestValidationError):
        campos = [
            {"campo": ".".join(str(p) for p in e["loc"][1:]), "mensagem": _mensagem(e)}
            for e in exc.errors()
        ]
        return _problema(
            request, 422, "validacao", "Dados inválidos",
            "Um ou mais campos não passaram na validação.", erros=campos,
        )

    @app.exception_handler(Exception)
    async def _inesperado(request: Request, exc: Exception):
        # Registra o erro completo no log do servidor; o cliente recebe só a mensagem genérica.
        log.exception("Erro inesperado em %s %s", request.method, request.url.path)
        # Não vaza stack trace para o cliente.
        return _problema(request, 500, "erro-interno", "Erro interno", "Tente novamente mais tarde.")
