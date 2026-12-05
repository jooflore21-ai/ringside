# 005 — Desenho técnico

Como a [spec](spec.md) será cumprida. **Uma migration nova (0003):** `ALTER TABLE pedido ADD COLUMN cancelamento_solicitado_em TIMESTAMPTZ NULL`. `pedido.status` já tem o `CHECK` dos cinco valores e `usuario` já tem tudo o que o perfil usa.

## Contrato da API

| Método e rota | Acesso | Sucesso | Erros | Requisito |
| --- | --- | --- | --- | --- |
| `GET /pedidos/meus` | Cliente (e admin, que recebe a própria lista, vazia) | 200 `PaginaPedidos` | 401, 422 | REQ-001 |
| `GET /pedidos/{id}` | Dono ou admin | 200 `PedidoDetalhe` | 401, 403, 404, 422 | REQ-002 |
| `GET /pedidos` | Admin (`?status=`, `?cancelamento_solicitado=`) | 200 `PaginaPedidosAdmin` | 401, 403, 422 | REQ-003 |
| `PATCH /pedidos/{id}/status` | Admin | 200 `PedidoDetalhe` | 401, 403, 404, 409, 422 | REQ-004, REQ-005 |
| `POST /pedidos/{id}/cancelamento` | Cliente dono | 200 `PedidoDetalhe` | 401, 403, 404, 409 | REQ-011 |
| `POST /pedidos/{id}/cancelamento/recusar` | Admin | 200 `PedidoDetalhe` | 401, 403, 404, 409 | REQ-011 |
| `PATCH /usuarios/me` | Logado | 200 `UsuarioSaida` | 401, 422 | REQ-006 |
| `PUT /usuarios/me/senha` | Logado | 204 | 401, 403, 422 | REQ-006 |

Ordem das rotas em `/pedidos`: `GET /meus` é declarada **antes** de `GET /{id}`, para "meus" não ser lido como id.

### Entrada e saída

- `PedidoDetalhe`: o `PedidoSaida` da fase 4 (`id`, `status`, `valor_total`, `criado_em`, `itens`) mais `cancelamento_solicitado` (booleano, de `cancelamento_solicitado_em`) e `cliente: {id, nome, email}` apenas quando quem pede é administrador (o campo é `null` para o dono, que já sabe quem é). Para o administrador o detalhe traz também `permitidos`, a lista dos próximos status válidos.
- `PedidoResumo` (lista): `id`, `status`, `valor_total`, `criado_em`, `cancelamento_solicitado`, `quantidade_itens` e, na lista do admin, `cliente: {nome, email}`.
- Páginas: o mesmo formato da vitrine (`itens`, `total`, `pagina`, `por_pagina`), reaproveitando `schemas/paginacao.py`.
- `StatusEntrada`: `{status}` com `Literal` dos cinco valores e `extra="forbid"`.
- `PerfilEntrada`: `{nome}` com as regras do `Nome` do cadastro, `extra="forbid"` (e-mail e papel caem em 422).
- `SenhaEntrada`: `{senha_atual, senha_nova}`; `senha_nova` com as mesmas regras do cadastro (8 a 72 bytes).
- **409** `/erros/transicao-invalida`, com `detail` do tipo "Não é possível passar de «enviado» para «cancelado»." e o campo extra `status_atual` e `permitidos` (lista dos próximos status válidos).

## Camadas

| Camada | Arquivos |
| --- | --- |
| Rotas | `rotas_pedidos.py` (6 rotas novas), `rotas_usuarios.py` (novo) |
| Serviços | `servicos/pedidos.py` (`listar_meus`, `listar_todos`, `obter`, `mudar_status`, `solicitar_cancelamento`, `recusar_cancelamento`), `servicos/usuarios.py` (`atualizar_nome`, `trocar_senha`) |
| Repositórios | `repositorios/pedidos.py` (páginas, `por_id`, `travar`), migration `0003_cancelamento_solicitado.py`, `repositorios/produtos.py` (`travar_para_compra` reaproveitado) |
| Regra de transição | tabela `TRANSICOES` em `servicos/pedidos.py`, um dicionário `{status: {próximos}}` |
| Schemas | `schemas/pedido.py` (resumos, detalhe, `StatusEntrada`), `schemas/usuario.py` |
| Erros | `TransicaoInvalida(Conflito)` em `core/erros.py`, com `extras()` |
| Testes | `tests/test_meus_pedidos.py`, `tests/test_gestao_pedidos.py`, `tests/test_perfil.py`, `tests/test_cancelamento.py` |

## Fluxo de `mudar_status`

1. Trava o pedido: `SELECT pedido WHERE id = :id FOR UPDATE`. Inexistente: 404.
2. Confere `novo in TRANSICOES[atual]`; senão `rollback` e `TransicaoInvalida`.
3. Se `novo == "cancelado"`: trava os produtos dos itens em ordem de id (mesma consulta da fase 4, sem exigir categoria ativa) e soma `quantidade` ao `estoque` de cada um.
4. Grava o novo status e apaga `cancelamento_solicitado_em`; um único `commit`.
5. Qualquer exceção: `rollback`; nada fica gravado.

`obter` busca o pedido pelo id (404 se não existe) e compara o dono: quem não é dono nem administrador recebe 403.

## Fluxo de `solicitar_cancelamento` e `recusar_cancelamento`

1. Trava o pedido (`FOR UPDATE`); inexistente: 404; de outro cliente: 403.
2. Solicitar: exige status em `aguardando_pagamento`, `pago` ou `enviado` e `cancelamento_solicitado_em` nulo; grava `now()`. Senão 409.
3. Recusar (admin): exige a marca preenchida; apaga a marca. Senão 409.
4. Aceitar é o `PATCH` de status para `cancelado` (fluxo acima), que já devolve o estoque.

## Telas (começando em 360 px)

| Rota | Tela | Notas |
| --- | --- | --- |
| `/meus-pedidos` | Lista de cartões (número, data, total, `SeloStatus`), paginada | Substitui o `EmConstrucao`; `RotaProtegida` já existe |
| `/meus-pedidos/:id` | Detalhe: itens, preços gravados, total, status; botão "Solicitar cancelamento" (com confirmação) quando permitido e aviso "Cancelamento solicitado" | Alvo do botão "Ver pedido" da confirmação |
| `/perfil` | Duas seções: nome; senha (atual, nova, repetir) | Entrada no `MenuConta` |
| `/admin/pedidos` | Cartões com cliente, total, status e selo "Cancelamento solicitado"; filtros por status e por solicitação na URL; paginação | Entra no `PainelAdmin` |
| `/admin/pedidos/:id` | Detalhe + botões das transições possíveis; cancelar e recusar usam `DialogoConfirmacao`; com solicitação pendente aparecem "Aceitar cancelamento" e "Recusar" | Botões vêm de `permitidos`, enviado pela API |

Reaproveita `SeloStatus`, `EstadoRequisicao`, `Paginacao`, `useCarregar`, `useFormulario`, `DialogoConfirmacao` e `formatarPreco`. O front mostra só as ações permitidas, mas a decisão é da API (409).

## Decisões

| Decisão | Motivo |
| --- | --- |
| Travar o pedido antes de decidir a transição | Dois administradores clicando juntos aplicam uma só transição; o segundo recebe 409 com o estado novo |
| Devolver estoque no mesmo `commit` do status | Status e estoque nunca ficam inconsistentes |
| `GET /meus` antes de `GET /{id}` | O FastAPI casa rotas na ordem de declaração |
| 403 para pedido alheio, 404 para inexistente | Decisão do autor: o erro diz que o recurso existe mas não é do usuário |
| Solicitação como coluna, não como novo status | Mantém o ciclo de cinco status do enunciado; o pedido segue no status dele até o administrador decidir |
| `permitidos` no detalhe do pedido (admin) | A tela não duplica a tabela de transições |
| 403 para "senha atual incorreta" | O interceptor do Axios trata 401 como sessão expirada e derrubaria o usuário |
