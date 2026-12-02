# 004 — Tarefas

Implementa a [spec](spec.md) seguindo o [desenho](design.md). Uma tarefa por commit, na ordem.

- [x] **TASK-001** [REQ-004 a REQ-006, NFR-005, NFR-006] Schemas, repositórios e serviço `pedidos.fechar` (trava, tudo-ou-nada, preço sob trava), com testes de serviço e concorrência
  - Commit: `feat(pedidos): fechamento de pedido em transação única`
  - Verificar: CA-06 a CA-10
- [x] **TASK-002** [REQ-007, NFR-004] `exige_cliente`, rota `POST /pedidos` e testes de rota
  - Commit: `feat(pedidos): rota POST /pedidos para clientes`
  - Verificar: CA-11, CA-12 e exemplos no `/docs`; `pytest` completo
- [x] **TASK-003** [REQ-001 a REQ-003, NFR-001 a NFR-003] Carrinho persistente e tela `/carrinho`
  - Commit: `feat(web): carrinho persistente e tela do carrinho`
  - Verificar: CA-01 a CA-05 em 360 px e em tela larga
- [x] **TASK-004** [REQ-008, NFR-001 a NFR-003] Finalizar pedido, 409 na tela e confirmação
  - Commit: `feat(web): finalizar pedido e confirmação`
  - Verificar: CA-13 a CA-15 em 360 px
- [x] **TASK-005** [todos] Registro da verificação e índice das specs no README
  - Commit: `docs: verificação da fase 4`
  - Verificar: todo critério com prova registrada abaixo

## Prova de cada critério de aceite

Backend: `pytest` completo, 182 testes passando (23 novos em `backend/tests/test_pedidos.py`).
Front-end: roteiro manual em 360 px no navegador interno, com conta de cliente de teste, mais `vite build` sem erros.

| Critério | Prova | Situação |
| --- | --- | --- |
| CA-01 | Roteiro manual: contador, total e subtotal acompanham as mudanças | Verificado |
| CA-02 | Roteiro manual: `+` desabilitado no limite do estoque; `DetalheProduto` soma o que já está no carrinho | Verificado |
| CA-03 | Roteiro manual: recarregar mantém o carrinho; o formato é validado em `lerCarrinho` (inválido vira vazio) | Verificado |
| CA-04 | Roteiro manual: aviso de preço alterado e de quantidade ajustada (30 → 20) por item | Verificado (preço e estoque); item retirado da loja coberto pelo código, não exercitado na tela |
| CA-05 | `Carrinho.jsx` mostra o aviso e "Tentar de novo" quando a API não responde | Não exercitado na tela (API não foi derrubada) |
| CA-06, CA-07 | `test_cliente_fecha_pedido_com_baixa_de_estoque`, `test_total_usa_decimal_exato`, `test_preco_gravado_nao_muda_quando_o_produto_muda` | Verificado |
| CA-08, CA-09 | `test_estoque_insuficiente_lista_o_item_e_nao_grava_nada`, `test_todos_os_problemas_aparecem_e_item_bom_nao_sofre_baixa` | Verificado |
| CA-10 | `test_duas_compras_da_ultima_unidade_so_uma_vence` e `test_muitas_compras_cruzadas_nao_vendem_alem_do_estoque` (10 threads, ordens opostas, sem deadlock) | Verificado |
| CA-11 | `test_corpo_invalido_da_422` (12 corpos) e `test_total_acima_do_limite_da_422_sem_gravar` | Verificado |
| CA-12 | `test_sem_token_da_401`, `test_admin_nao_compra` | Verificado |
| CA-13 | Roteiro manual: confirmação com número, itens e total; carrinho e contador zerados; botão desabilitado durante o envio | Verificado |
| CA-14 | Roteiro manual: estoque reduzido por fora, 409 listado por item e carrinho ajustado (20 → 5); novo envio deu 201 | Verificado |
| CA-15 | Roteiro manual: visitante vê "Entrar para finalizar", que leva ao login com `state.de = /carrinho`; a volta ao carrinho depende do `Login` da fase 1 e não foi refeita com login nesta rodada | Parcial |

Observação: ao recarregar `/pedido/confirmado`, o navegador mantém o estado da navegação no histórico, então a confirmação continua na tela (e não volta ao catálogo, como a spec previa). Sem esse estado, por exemplo ao abrir o endereço em outra aba, a página redireciona ao catálogo. A diferença é benigna e fica registrada aqui.
