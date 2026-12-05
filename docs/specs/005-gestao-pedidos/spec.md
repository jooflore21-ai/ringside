# 005 — Meus pedidos, perfil e gestão de pedidos

**Requisitos:** RF09, RF10 e "editar o próprio perfil" (perfil do cliente, enunciado seção 2.1). **Branch:** `feature/gestao-pedidos` (a partir da `main`, depois da fase 4).
**Versão:** 1.1. **Status:** aprovada em 2026-12-02 (ajustada em 2026-12-02 com as decisões do autor).

## Objetivo

O cliente acompanha os próprios pedidos e cuida do próprio cadastro. O administrador vê todos os pedidos e leva cada um pelo ciclo `aguardando_pagamento → pago → enviado → entregue`, ou o cancela. O cliente pode **solicitar** o cancelamento e o administrador decide. Cancelar devolve o estoque, mesmo de pedido já enviado.

## Atores

| Ator | O que faz aqui |
| --- | --- |
| Cliente | Lista e abre os próprios pedidos; solicita o cancelamento de um pedido; edita nome e senha |
| Administrador | Lista todos os pedidos (com filtro por status e por cancelamento solicitado), abre qualquer um, altera o status e decide as solicitações de cancelamento |
| Visitante | Nada: toda rota desta fase exige login |

## Requisitos funcionais

| Código | Requisito | Critérios |
| --- | --- | --- |
| REQ-001 | `GET /pedidos/meus` deve listar só os pedidos de quem pede, do mais novo ao mais antigo, com paginação. | CA-01, CA-02 |
| REQ-002 | `GET /pedidos/{id}` deve mostrar o pedido completo ao dono e ao administrador; para outro cliente responde 403 (e 404 se o pedido não existe). | CA-03, CA-04 |
| REQ-003 | `GET /pedidos` (admin) deve listar todos os pedidos, com paginação, filtro por status e o cliente de cada um. | CA-05, CA-06 |
| REQ-004 | `PATCH /pedidos/{id}/status` (admin) deve aplicar só as transições permitidas; as demais respondem 409. | CA-07, CA-08 |
| REQ-005 | Cancelar um pedido, em qualquer status até `enviado`, deve devolver o estoque dos itens na mesma transação da mudança de status. | CA-09, CA-10 |
| REQ-011 | O cliente deve poder solicitar o cancelamento do próprio pedido (`POST /pedidos/{id}/cancelamento`); o administrador aceita (cancelando o pedido) ou recusa (`POST /pedidos/{id}/cancelamento/recusar`). | CA-17, CA-18, CA-19 |
| REQ-006 | `PATCH /usuarios/me` deve alterar o nome; `PUT /usuarios/me/senha` deve trocar a senha mediante a senha atual. | CA-11, CA-12 |
| REQ-007 | A tela "Meus pedidos" e o detalhe do pedido devem mostrar itens, total e status, e permitir solicitar o cancelamento. | CA-13, CA-17 |
| REQ-008 | A tela do administrador deve listar, filtrar, mudar o status e decidir solicitações de cancelamento, mostrando só as ações possíveis. | CA-14, CA-19 |
| REQ-009 | A tela "Meu perfil" deve editar o nome e trocar a senha. | CA-15 |
| REQ-010 | Toda tela deve tratar carregamento, erro e lista vazia. | CA-17 | Cliente solicita o cancelamento de pedido seu em `aguardando_pagamento`, `pago` ou `enviado` | 200 com o pedido marcado (`cancelamento_solicitado: true`); status e estoque não mudam |
| CA-18 | Solicitar com pendente, em `entregue`/`cancelado`, em pedido alheio ou inexistente; solicitar como administrador | 409, 409, 403, 404; administrador também recebe 403; nada muda |
| CA-19 | Administrador aceita ou recusa | Aceitar cancela o pedido e devolve o estoque; recusar apaga a marca e mantém o status; recusar sem pendência dá 409 |
| CA-16 |

## Requisitos não funcionais

| Código | Requisito | Como medir |
| --- | --- | --- |
| NFR-001 | Telas usáveis em 360 px | Sem rolagem horizontal; alvos de toque de 44 px; lista como cartões, não tabela |
| NFR-002 | Acessibilidade básica | Status com texto (não só cor), `label` nos campos, mudanças anunciadas |
| NFR-003 | Rotas documentadas | Exemplos de sucesso, 401, 403, 404, 409 e 422 em `/docs` |
| NFR-004 | Duas mudanças de status simultâneas não se atropelam | Linha do pedido travada; teste de concorrência |

## Regras de negócio

| Regra | Descrição |
| --- | --- |
| RN-01 | Transições permitidas: `aguardando_pagamento → pago`, `aguardando_pagamento → cancelado`, `pago → enviado`, `pago → cancelado`, `enviado → entregue`, `enviado → cancelado`. `entregue` e `cancelado` são finais. Qualquer outra (inclusive repetir o status atual) responde 409 `transicao-invalida`. |
| RN-02 | O cancelamento vale em qualquer status até `enviado`. Pedido `enviado` cancelado conta como devolvido: a mercadoria volta ao estoque. `entregue` não cancela. |
| RN-03 | Cancelar soma de volta ao estoque a quantidade de cada item, na mesma transação do novo status. As linhas dos produtos são travadas em ordem de id, como na fase 4. Produto desativado também recebe o estoque de volta. |
| RN-04 | O pedido é travado (`SELECT ... FOR UPDATE`) antes de conferir a transição: dois administradores agindo ao mesmo tempo não aplicam duas transições sobre o mesmo estado. |
| RN-05 | Quem não é dono do pedido e não é administrador recebe **403**; pedido que não existe, 404. Sem token, 401. Decisão do autor: a resposta deixa claro que o recurso existe e é de outra pessoa. |
| RN-06 | `GET /pedidos/meus` e `GET /pedidos/{id}` do cliente nunca mostram dados de outro usuário. O administrador vê, em cada pedido, nome e e-mail do cliente. |
| RN-07 | O nome do produto no pedido vem do cadastro atual; só o preço é congelado (RN-13 da fase 4). |
| RN-08 | Listas: mais novos primeiro (`criado_em` e `id` decrescentes), página de 10 por padrão, no máximo 50, como na vitrine. |
| RN-09 | O corpo de `PATCH /pedidos/{id}/status` é `{status}`; valor fora dos cinco status é 422. Campo extra é recusado. |
| RN-10 | O cliente edita **só o nome** (2 a 120 caracteres). O e-mail é a identidade de login e não muda nesta fase. O papel nunca é editável. |
| RN-11 | Trocar a senha exige `senha_atual` correta e `senha_nova` com 8 a 72 bytes, diferente da atual. Errar a senha atual responde 403 com mensagem clara, e não 401, para a tela não confundir com sessão expirada. |
| RN-12 | O token continua valendo após a troca de senha (a fase 1 não tem revogação); isso fica fora do escopo. |
| RN-13 | O cliente só solicita o cancelamento de pedido **dele** com status `aguardando_pagamento`, `pago` ou `enviado`. Fica registrado em `pedido.cancelamento_solicitado_em` (migration 0003, coluna `TIMESTAMPTZ` nula); o status **não** muda até o administrador decidir. Solicitar de novo enquanto há uma pendente, ou em `entregue`/`cancelado`, responde 409. |
| RN-14 | O administrador aceita a solicitação mudando o status para `cancelado` (RN-03, com devolução de estoque) ou a recusa: a marca é apagada e o pedido segue como estava. Recusar sem solicitação pendente responde 409. O cliente pode solicitar de novo depois. |
| RN-15 | O administrador também pode cancelar sem solicitação (RN-01). Ao cancelar, a marca de solicitação é apagada. |

## Critérios de aceite

| Código | Dado / quando | Então |
| --- | --- | --- |
| CA-01 | Cliente com pedidos chama `GET /pedidos/meus` | Só os dele, do mais novo ao mais antigo, com paginação e itens |
| CA-02 | Cliente sem pedidos | Lista vazia, 200 |
| CA-03 | Dono abre `GET /pedidos/{id}` | 200 com itens, preço gravado, subtotal, total, status e data |
| CA-04 | Outro cliente pede o pedido; id inexistente | 403 para o pedido alheio e 404 para o inexistente; sem token, 401; administrador, 200 |
| CA-05 | Administrador chama `GET /pedidos` | Todos os pedidos, com nome e e-mail do cliente, paginados; cliente comum recebe 403 |
| CA-06 | `GET /pedidos?status=pago`, e `?cancelamento_solicitado=true` | Só pedidos pagos / só pedidos com solicitação pendente; status inválido é 422 |
| CA-07 | `PATCH` com transição permitida | 200 com o pedido atualizado |
| CA-08 | `PATCH` com transição proibida (ex.: `aguardando_pagamento → enviado`, `entregue → pago`, repetir status) | 409 `transicao-invalida` informando o status atual; nada muda |
| CA-09 | Cancelar pedido aguardando, pago ou enviado | Status `cancelado` e estoque de cada item aumenta da quantidade comprada |
| CA-10 | Cancelar duas vezes, ou cancelar `entregue` | 409; o estoque não é devolvido de novo |
| CA-11 | `PATCH /usuarios/me` com nome válido / inválido | 200 com o usuário novo / 422; e-mail e papel enviados são recusados (422) |
| CA-12 | `PUT /usuarios/me/senha` com senha atual certa / errada / nova fraca | 204 e o login passa a aceitar a nova / 403 / 422; a senha antiga deixa de valer |
| CA-13 | Cliente abre "Meus pedidos" e um pedido | Lista em cartões com número, data, total e status; detalhe com itens |
| CA-14 | Administrador abre "Pedidos", filtra e muda o status | Só aparecem os botões das transições possíveis; ao confirmar, o status muda na tela; cancelar pede confirmação |
| CA-15 | Cliente edita o nome e troca a senha pela tela | Nome novo no menu da conta; erro de senha atual aparece no campo certo |
| CA-17 | Cliente solicita o cancelamento de pedido seu em `aguardando_pagamento`, `pago` ou `enviado` | 200 com o pedido marcado (`cancelamento_solicitado: true`); status e estoque não mudam |
| CA-18 | Solicitar com pendente, em `entregue`/`cancelado`, em pedido alheio ou inexistente; solicitar como administrador | 409, 409, 403, 404; administrador também recebe 403; nada muda |
| CA-19 | Administrador aceita ou recusa | Aceitar cancela o pedido e devolve o estoque; recusar apaga a marca e mantém o status; recusar sem pendência dá 409 |
| CA-16 | API fora do ar, lista vazia, pedido inexistente | Mensagem de erro com "Tentar de novo", mensagem de vazio, "Pedido não encontrado" |

## Fora do escopo

- Pagamento real: "pago" é marcado à mão pelo administrador.
- Cancelamento imediato pelo cliente: ele só solicita, quem decide é o administrador.
- Estorno de pagamento e logística reversa; devolver o estoque é só a contagem.
- Alterar e-mail, recuperar senha, revogar tokens, apagar conta.
- Histórico de mudanças de status, notificações, nota fiscal.
- Busca de pedidos por cliente ou por data.

## Decisões registradas

Decididas pelo autor em 2026-12-02:

1. **Cancelamento vale até `enviado`, com retorno ao estoque** (RN-02, RN-03).
2. **Perfil edita só nome e senha**, não o e-mail (RN-10).
3. **Pedido de outro cliente responde 403** (RN-05); 404 só quando o pedido não existe.
4. **O cliente solicita o cancelamento e o administrador decide** (RN-13, RN-14). Isso exige uma migration (0003) com a coluna `cancelamento_solicitado_em`; a fase 8 do plano, que previa a 0003 para o autenticador, passa a usar os números seguintes.
