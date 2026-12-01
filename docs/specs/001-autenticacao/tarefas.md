# 001 — Tarefas e verificação

Implementa a [spec](spec.md) seguindo o [desenho](design.md).

## Tarefas por commit

- [x] 1. Schemas e repositório de usuários
- [x] 2. Serviço de registro e login com bcrypt e JWT
- [x] 3. Rotas `/auth` e dependências `usuario_atual` e `exige_admin`
- [x] 4. Testes de registro, login, 401 e 403
- [x] 5. Logout automático em 401 e validação do token ao abrir
- [x] 6. Cabeçalho mobile first com menu da conta
- [x] 7. Telas de login e cadastro

## Como rodar os testes

Com o sistema no ar (`docker compose up`):

```bash
docker compose exec api sh -c "pip install -r requirements-dev.txt && pytest"
```

Os testes usam um banco separado, `<POSTGRES_DB>_teste`, criado na primeira execução.

## Prova de cada critério de aceite

Verificação de 29/11/2026: 37 testes passando e roteiro manual no navegador.

| Critério | Prova | Situação |
| --- | --- | --- |
| CA-01 | `test_registro.py` (`test_ca01_*`); no banco, hash `$2b$` e papel `cliente` | Verificado |
| CA-02 | `test_registro.py` (`test_ca02_*`) | Verificado |
| CA-03 | `test_registro.py` (`test_ca03_*`); na tela, erro no campo e-mail | Verificado |
| CA-04 | `test_registro.py` (`test_ca04_*`) | Verificado |
| CA-05 | `test_login.py` (`test_ca05_*`) | Verificado |
| CA-06 | `test_login.py` (`test_ca06_*`); na tela, alerta genérico | Verificado |
| CA-07 | `test_login.py` (`test_ca07_*`); login do administrador do `.env` | Verificado |
| CA-08 | `test_acesso.py` (`test_ca08_*`) | Verificado |
| CA-09 | `test_acesso.py` (`test_ca09_*`) | Verificado |
| CA-10 | `test_acesso.py` (`test_ca10_*`); botão Authorize visível em `/docs` | Verificado |
| CA-11 | Cadastro pela tela: conta criada e login automático | Verificado |
| CA-12 | Envio vazio mostra o erro em cada campo e foca o primeiro; 409 no campo e-mail | Verificado |
| CA-13 | Recarregar `/meus-pedidos` mantém a sessão; com a API fora, aparece "Tentar de novo" | Verificado |
| CA-14 | Token inválido guardado: logout, ida ao login e aviso de sessão expirada | Verificado na abertura do app. A expiração no meio do uso será exercitada quando houver outras rotas autenticadas (fase 2) |
| CA-15 | Cliente sem link Admin e barrado em `/admin`; administrador com o link no menu (celular) e na barra (tela larga) | Verificado |
| CA-16 | Viewport de 360 px sem rolagem horizontal; alvos de 44 px; cadastro, login e menu da conta pelo teclado | Verificado no navegador do computador. Falta conferir em um celular real |
