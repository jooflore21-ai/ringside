# 005 — Tarefas

Implementa a [spec](spec.md) seguindo o [desenho](design.md). Uma tarefa por commit, na ordem.

- [x] **TASK-001** [REQ-001 a REQ-005, REQ-011, NFR-003, NFR-004] Migration 0003, leitura (`/pedidos/meus`, `/pedidos/{id}`, `/pedidos`), mudança de status com devolução de estoque e solicitação de cancelamento, com testes
  - Commit: `feat(pedidos): meus pedidos, gestão de status e cancelamento solicitado`
  - Verificar: CA-01 a CA-10, CA-17 a CA-19
- [x] **TASK-002** [REQ-006] `PATCH /usuarios/me` e `PUT /usuarios/me/senha`, com testes
  - Commit: `feat(usuarios): editar nome e trocar senha`
  - Verificar: CA-11, CA-12
- [x] **TASK-003** [REQ-007, REQ-009, REQ-010, NFR-001, NFR-002] Telas "Meus pedidos", detalhe (com solicitar cancelamento) e "Meu perfil"
  - Commit: `feat(web): meus pedidos e perfil`
  - Verificar: CA-13, CA-15, CA-16, CA-17 em 360 px
- [x] **TASK-004** [REQ-008, REQ-010, NFR-001, NFR-002] Telas de pedidos do administrador, com decisão de cancelamento
  - Commit: `feat(web): gestão de pedidos do administrador`
  - Verificar: CA-14, CA-16, CA-19 em 360 px
- [x] **TASK-005** [todos] Registro da verificação e índice das specs no README
  - Commit: `docs: verificação da fase 5`
  - Verificar: todo critério com prova registrada abaixo

## Prova de cada critério de aceite

Backend: `pytest` completo, 247 testes passando (65 novos: `test_meus_pedidos.py`, `test_gestao_pedidos.py`, `test_perfil.py`). Front-end: `vite build` sem erros; roteiro do cliente em 360 px no navegador interno e do administrador no Chrome.

| Critério | Prova | Situação |
| --- | --- | --- |
| CA-01 a CA-02 | `test_meus_pedidos_so_os_do_proprio_cliente_do_mais_novo_ao_mais_antigo`, `test_meus_pedidos_vazio_da_200`, `test_meus_pedidos_pagina` | Verificado |
| CA-03 a CA-04 | `test_dono_ve_o_pedido_completo`, `test_pedido_de_outro_cliente_da_403`, `test_pedido_inexistente_da_404`, `test_detalhe_exige_login`, `test_admin_ve_qualquer_pedido_com_cliente_e_permitidos` | Verificado |
| CA-05 a CA-06 | `test_admin_lista_todos_com_cliente`, `test_admin_filtra_por_status`, `test_status_invalido_da_422`, `test_admin_filtra_cancelamento_solicitado`, `test_lista_do_admin_recusa_cliente_e_visitante` | Verificado |
| CA-07 a CA-08 | `test_transicao_permitida` (6 casos), `test_transicao_proibida_da_409_e_nao_muda_nada` (10 casos) | Verificado |
| CA-09 a CA-10 | `test_cancelar_devolve_o_estoque` (aguardando, pago, enviado), `test_cancelar_duas_vezes_nao_devolve_de_novo`, `test_dois_cancelamentos_simultaneos_devolvem_uma_vez_so` (threads) | Verificado |
| CA-11 a CA-12 | `test_perfil.py` (nome, 422 com e-mail/papel, troca de senha, 403, 422, senha igual) | Verificado |
| CA-13 | Roteiro em 360 px: lista em cartões e detalhe com itens e total | Verificado |
| CA-14 | Roteiro no Chrome (janela estreita): lista com cliente, selo e filtros; no detalhe só aparecem as ações permitidas (aguardando: pagar/cancelar; pago: enviar/cancelar; cancelado: nenhuma); cancelar pede confirmação e o estoque da caneca voltou de 29 para 30 | Verificado |
| CA-15 | Roteiro em 360 px: nome atualizado no menu da conta; senha atual errada aparece no campo certo. A troca de senha bem-sucedida é coberta pelo teste de API | Verificado |
| CA-16 | Estados de carregamento, erro e vazio usam `EstadoRequisicao`; "Pedido não encontrado" no detalhe | Parcial (API fora do ar não exercitado na tela) |
| CA-17 a CA-19 | `test_gestao_pedidos.py` (solicitar, repetir, finalizados, alheio, admin e visitante, aceitar, recusar). Na tela: o cliente solicita (diálogo, selo e aviso) e o administrador vê o aviso, recusa (a marca some e o status fica) e cancela | Verificado |
