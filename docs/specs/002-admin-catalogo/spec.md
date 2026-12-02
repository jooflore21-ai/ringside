# 002 — Administração do catálogo

**Requisitos:** RF03 e RF04. **Branch:** `feature/admin-catalogo` (a partir da `main`, depois da fase 1).
**Versão:** 1.0. **Status:** aprovada em 2026-12-01.

## Objetivo

O administrador mantém as categorias e os produtos da loja, inclusive preço e estoque, pelo celular ou pelo computador.

## Atores

| Ator | O que faz aqui |
| --- | --- |
| Administrador | Cria, lista, edita, desativa e reativa categorias e produtos |
| Visitante e cliente | Só consultam as categorias ativas |

## Requisitos funcionais

| Código | Requisito | Critérios |
| --- | --- | --- |
| REQ-001 | O sistema deve listar publicamente as categorias ativas. | CA-01 |
| REQ-002 | O administrador deve criar e editar categorias com nome único. | CA-02, CA-03 |
| REQ-003 | O administrador deve desativar e reativar categorias, sem apagar registros. | CA-04 |
| REQ-004 | O administrador deve listar todas as categorias e todos os produtos, inclusive os inativos. | CA-05 |
| REQ-005 | O administrador deve criar e editar produtos com nome, descrição, preço, estoque, categoria, imagem (URL) e status. | CA-06, CA-07, CA-08 |
| REQ-006 | O administrador deve desativar e reativar produtos, sem apagar registros. | CA-09 |
| REQ-007 | O sistema deve negar as operações administrativas a quem não é administrador. | CA-10 |
| REQ-008 | A área administrativa deve validar os formulários e mostrar os erros da API. | CA-11 |

## Requisitos não funcionais

| Código | Requisito | Como medir |
| --- | --- | --- |
| NFR-001 | Telas usáveis em 360 px | Sem rolagem horizontal; alvos de toque de 44 px |
| NFR-002 | Estados de carregamento, erro e lista vazia | Roteiro manual em cada tela |
| NFR-003 | Acessibilidade básica | `label` em todos os campos; tudo alcançável pelo teclado; `alt` nas imagens |
| NFR-004 | Rotas principais documentadas | Exemplos visíveis em `/docs` |
| NFR-005 | Listas administrativas paginadas | No máximo 50 itens por resposta |

## Regras de negócio

| Regra | Descrição |
| --- | --- |
| RN-01 | Nome de categoria: 2 a 80 caracteres, sem espaços nas pontas, único sem diferenciar maiúsculas. |
| RN-02 | Nome de produto: 2 a 150 caracteres. Descrição opcional, até 2000. |
| RN-03 | Preço maior que zero, com no máximo 2 casas decimais, até 99999999.99. |
| RN-04 | Estoque inteiro, maior ou igual a zero. |
| RN-05 | Imagem opcional; quando houver, URL `http` ou `https` com até 500 caracteres. |
| RN-06 | Um produto só pode ser criado em, ou movido para, uma categoria existente e ativa. |
| RN-07 | "Excluir" significa desativar (`ativo = false`). Reativar é permitido. |
| RN-08 | Editar um produto preserva os vínculos com evento, lutador, facção e cinturão. |
| RN-09 | Uma categoria com produtos ativos não pode ser desativada (409). |
| RN-10 | Um produto só fica ativo, ou muda de categoria, se a categoria for ativa; assim um produto ativo nunca está numa categoria inativa. |

## Critérios de aceite

| Código | Dado / quando | Então |
| --- | --- | --- |
| CA-01 | `GET /categorias` sem login | 200 só com categorias ativas, em ordem alfabética |
| CA-02 | Administrador cria ou edita categoria válida | 201 ou 200 com a categoria |
| CA-03 | Nome de categoria repetido, mesmo mudando maiúsculas | 409; nome inválido, 422 |
| CA-04 | Desativar categoria sem produtos ativos | 204; some da lista pública e continua na do administrador. Com produtos ativos, 409 (RN-09) |
| CA-05 | Administrador lista categorias e produtos | Inclui inativos; produtos paginados, com o total |
| CA-06 | Produto válido criado ou editado | 201 ou 200; preço gravado sem perda de centavos |
| CA-07 | Preço, estoque, nome, imagem ou categoria fora das regras | 422 com o campo e a mensagem; categoria inativa, 409 |
| CA-08 | Edição de um ingresso ou produto com vínculo | O vínculo continua o mesmo |
| CA-09 | Desativar produto | 204; o registro continua no banco; reativar volta a `ativo` |
| CA-10 | Rota administrativa sem token, ou como cliente | 401 sem token; 403 para cliente |
| CA-11 | Formulário com erro no cliente ou vindo da API | Erro no campo, com foco no primeiro |
| CA-12 | Sessão expira durante o uso da área administrativa | Logout e ida para o login (completa o CA-14 da fase 1) |
| CA-13 | Desativar pela tela | Pede confirmação antes |

## Fora do escopo

- Catálogo público, busca, filtro e detalhe do produto (fase 3).
- Upload de imagem (opcional do enunciado).
- Pedidos e baixa de estoque (fases 4 e 5).
- Escolher vínculo com evento, lutador, facção ou cinturão no formulário (fase 6).

## Perguntas em aberto

Nenhuma. Decididas em 2026-12-01: RN-09 bloqueia a desativação (409) e o vínculo com evento ou lutador fica para a fase 6.
