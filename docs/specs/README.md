# Como o Ringside é desenvolvido

Duas práticas valem para todas as fases: **spec-driven development** (a especificação vem antes do código) e **mobile first** (a tela é desenhada primeiro para o celular).

## Spec-driven development

Cada fase tem uma pasta `docs/specs/NNN-nome/` com três arquivos, escritos nesta ordem:

| Arquivo | Responde | Conteúdo |
| --- | --- | --- |
| `spec.md` | O quê e por quê | Requisitos do trabalho atendidos, regras de negócio, critérios de aceite numerados (`CA-NN`) e o que fica fora do escopo |
| `design.md` | Como | Contrato da API, camadas e arquivos, telas (começando em 360 px) e decisões técnicas |
| `tarefas.md` | Em que ordem e como provar | Tarefas por commit e a tabela que liga cada critério de aceite ao teste ou à verificação |

Regras:

1. Nenhum código da fase começa antes da `spec.md` e do `design.md` estarem aprovados.
2. Todo critério de aceite tem uma prova: um teste automatizado ou um roteiro de verificação.
3. Se o comportamento precisar mudar, a spec muda primeiro, e o código depois.
4. A fase está pronta quando todos os critérios de `tarefas.md` estão verificados.

O OpenAPI (`/docs`) continua sendo gerado pelo código (*code-first*, com FastAPI e Pydantic). A spec descreve a intenção e o contrato esperado, e os testes conferem se o código a cumpre.

## Mobile first

- A base de cada tela é a de **360 px** de largura. Telas maiores são acréscimos, feitos com os breakpoints do Material UI (`{ xs: ..., sm: ..., md: ... }`, em que `xs` é o ponto de partida).
- Nenhuma rolagem horizontal em 360 px.
- Alvos de toque com pelo menos 44 × 44 px.
- Formulários em uma coluna, campos na largura toda, com `autocomplete` e o teclado certo (`type="email"`).
- O que não cabe no cabeçalho do celular vai para um menu.

## Princípios que não mudam

- Camadas: rotas → serviços → repositórios → modelos. Regra de negócio fica no serviço.
- Erros no formato Problem Details (RFC 9457).
- Nenhum segredo no código: tudo vem do `.env`.
- O banco só muda por migration, e migrations já aplicadas não são editadas.
- Segurança é decidida no back-end; a proteção no front é só experiência de uso.
- Toda tela que consome a API trata carregamento, erro e lista vazia.
- Acessibilidade básica: HTML semântico, `label` nos campos e uso completo pelo teclado.

## Fases

| Spec | Entrega | Requisitos |
| --- | --- | --- |
| [001-autenticacao](001-autenticacao/spec.md) | Cadastro, login e perfis | RF01, RF02 |
| [002-admin-catalogo](002-admin-catalogo/spec.md) | Administração de categorias e produtos | RF03, RF04 |
| [003-vitrine](003-vitrine/spec.md) | Catálogo público e detalhe do produto | RF05, RF06 |
| [004-pedido](004-pedido/spec.md) | Carrinho e fechamento de pedido | RF07, RF08 |
| [005-gestao-pedidos](005-gestao-pedidos/spec.md) | Meus pedidos, perfil e gestão de pedidos | RF09, RF10, perfil |
| [006-tema-wrestling](006-tema-wrestling/spec.md) | Lutadores, facções, cinturões (com interino), eventos e card de lutas | Tema do projeto |
| [007-qualidade](007-qualidade/spec.md) | Requisitos não funcionais, acessibilidade, correções, CI e documentação | Seções 4 a 6 do enunciado |
