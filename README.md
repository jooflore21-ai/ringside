# Ringside — loja de ingressos e merch de wrestling

Trabalho final de Desenvolvimento de Aplicações Web (UNOCHAPECÓ).
Loja virtual full-stack de uma promoção de wrestling fictícia: o fã compra
ingressos e produtos; o administrador (Booker) gerencia eventos, lutadores,
produtos, estoque e pedidos.

## Stack

| Camada | Tecnologia |
| --- | --- |
| Banco | PostgreSQL 16 + migrations com Alembic |
| Back-end | Python, FastAPI, Pydantic, SQLAlchemy 2.0 |
| Front-end | React + Vite, Material UI, React Router, Axios |
| Infra | Docker Compose (db + api + web) |

## Como rodar

```bash
cp .env.example .env      # depois troque as senhas e a JWT_SECRET
docker compose up --build
```

| Endereço | O que é |
| --- | --- |
| http://localhost:5173 | Front-end |
| http://localhost:8000/docs | Documentação da API (Swagger) |
| http://localhost:8000/saude | API e banco no ar |

O banco fica acessível na sua máquina pela porta **5433** (DBeaver/pgAdmin), para não colidir com um PostgreSQL já instalado.

Ao subir, a API aplica as migrations e roda o seed (1 admin, 3 categorias,
15 produtos, 2 eventos, 5 lutadores, 2 facções, 2 cinturões). O login do admin é o `ADMIN_EMAIL` /
`ADMIN_SENHA` do `.env`.

Recomeçar do zero (apaga o banco): `docker compose down -v && docker compose up --build`

## Testes

Com o sistema no ar:

```bash
docker compose exec api sh -c "pip install -r requirements-dev.txt && pytest"
```

Os testes usam um banco separado (`<POSTGRES_DB>_teste`) e não mexem nos dados da loja.
O GitHub Actions ([`.github/workflows/testes.yml`](.github/workflows/testes.yml)) roda os testes e o build do
front a cada push e Pull Request.

## Telas e rotas

| Quem | Telas |
| --- | --- |
| Visitante | `/` (catálogo com busca, filtro e paginação), `/produtos/:id`, `/carrinho`, `/eventos`, `/lutadores`, `/faccoes`, `/cinturoes` (e o detalhe de cada um), `/login`, `/cadastro` |
| Cliente | `/meus-pedidos`, `/meus-pedidos/:id`, `/perfil` |
| Administrador | `/admin`, `/admin/produtos`, `/admin/categorias`, `/admin/pedidos`, `/admin/eventos` (com card de lutas), `/admin/lutadores`, `/admin/faccoes`, `/admin/cinturoes` (com painel do campeão) |

Principais rotas da API (a lista completa, com exemplos, está no Swagger):

| Rota | Acesso |
| --- | --- |
| `POST /auth/registro`, `POST /auth/login` | público |
| `GET /produtos?busca=&categoria=&pagina=`, `GET /produtos/{id}`, `GET /categorias` | público |
| `POST`, `PUT`, `DELETE` em `/produtos` e `/categorias` | administrador |
| `POST /pedidos`, `GET /pedidos/meus` | cliente |
| `GET /pedidos`, `PATCH /pedidos/{id}/status` | administrador |
| `POST /pedidos/{id}/cancelamento` | cliente dono |

## Decisões técnicas

| Decisão | Motivo |
| --- | --- |
| Dinheiro em `NUMERIC(10,2)` e `Decimal` | `FLOAT` não representa centavos exatamente |
| Preço gravado em `item_pedido` | Mudar o produto não altera pedidos antigos |
| Pedido em uma transação, com as linhas dos produtos travadas (`SELECT ... FOR UPDATE`, em ordem de id) | Sem venda acima do estoque e sem deadlock; faltando um item, nada é gravado e a API responde 409 |
| Preço e total calculados no servidor | O que vem do navegador não é confiável |
| Carrinho no `localStorage` | O visitante compra sem conta; o servidor confere tudo ao fechar o pedido, então uma tabela de carrinho não acrescentaria segurança |
| Token JWT no `localStorage`, com validade curta | Simples para a SPA; o risco (script injetado) é reduzido pelo escape do React. Cookie `HttpOnly` seria o próximo passo em produção |
| Permissão conferida na API | A proteção de rota no front é só experiência de uso |
| Erros em Problem Details (RFC 9457) | Um formato só, tratado em um lugar |

## Roteiro de demonstração

1. Catálogo no celular: buscar "gaucho" (acha "Gaúcho"), filtrar por categoria e paginar.
2. Criar uma conta, montar o carrinho e fechar o pedido; mostrar o estoque baixando.
3. Em "Meus pedidos", solicitar o cancelamento.
4. Entrar como administrador: aceitar o cancelamento e mostrar o estoque voltando.
5. Cadastrar um produto, montar o card de um evento e coroar um campeão.
6. Mostrar o Swagger (`/docs`) e os testes passando no GitHub Actions.

## Como o projeto é desenvolvido

- **Spec-driven development:** cada fase começa pela especificação em [`docs/specs/`](docs/specs/README.md).
- **Mobile first:** as telas são desenhadas para 360 px e depois ampliadas.

## Estrutura

```
backend/
  app/
    api/rotas/     rotas (só traduzem HTTP)
    schemas/       DTOs Pydantic de entrada e saída
    servicos/      regras de negócio
    repositorios/  acesso a dados
    models/        tabelas SQLAlchemy
    core/          config, segurança (bcrypt/JWT), erros RFC 9457
    db/            conexão e sessão por requisição
    seed.py        carga inicial
  alembic/versions migrations
frontend/
  src/
    api/           cliente Axios
    contexts/      AuthContext e CarrinhoContext
    components/    componentes reutilizáveis
    pages/         telas
    hooks/         lógica compartilhada entre telas
    validacao/     validação no cliente
backend/tests/     testes da API (pytest)
docs/              modelo de dados, DER e specs
```

A apresentação está em [`docs/apresentacao/index.html`](docs/apresentacao/index.html): baixe e abra no navegador
(setas para navegar, `N` mostra as notas, `F` tela cheia). Há também uma versão em
[PowerPoint](docs/apresentacao-ringside.pptx).

O modelo de dados atual (DER e tabelas) está em [`docs/modelo-logico.md`](docs/modelo-logico.md).

## Fluxo de trabalho no Git

- `main` sempre funcionando.
- Cada funcionalidade numa branch `feature/...`, unida por Pull Request.
- Commits pequenos e descritivos.
