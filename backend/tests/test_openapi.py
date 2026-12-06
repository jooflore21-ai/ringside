"""O Swagger tem resumo, erros e exemplos (docs/specs/007-qualidade, CA-11 e CA-29)."""

import json

from app.main import app


def _operacoes(contrato):
    for caminho, operacoes in contrato["paths"].items():
        for metodo, operacao in operacoes.items():
            yield f"{metodo.upper()} {caminho}", operacao


def test_ca11_toda_rota_tem_resumo():
    assert [nome for nome, op in _operacoes(app.openapi()) if not op.get("summary")] == []


def test_ca11_rota_que_recebe_algo_documenta_os_erros():
    sem_erros = [
        nome for nome, op in _operacoes(app.openapi())
        if (op.get("parameters") or op.get("requestBody") or op.get("security"))
        and not any(codigo.startswith("4") for codigo in op["responses"])
    ]
    assert sem_erros == []


def test_ca11_rota_com_corpo_tem_exemplo():
    contrato = app.openapi()
    sem_exemplo = []
    for nome, op in _operacoes(contrato):
        for conteudo in op.get("requestBody", {}).get("content", {}).values():
            esquema = conteudo["schema"]
            if "$ref" in esquema:
                esquema = contrato["components"]["schemas"][esquema["$ref"].split("/")[-1]]
            if not any(chave in origem for origem in (conteudo, esquema) for chave in ("example", "examples")):
                sem_exemplo.append(nome)
    assert sem_exemplo == []


def test_ca29_exemplos_sem_mensagem_em_ingles():
    assert "Input should" not in json.dumps(app.openapi())
