# 007 — Tarefas

Implementa a [spec](spec.md) seguindo o [desenho](design.md). Uma tarefa por commit, na ordem.

- [ ] **TASK-001** [REQ-001, REQ-002] Subida do zero, seed, segredos e CORS; corrigir o que falhar
  - Commit: `fix: subida do zero e segurança`
  - Verificar: CA-01 a CA-04
- [ ] **TASK-002** [REQ-010] Regras na API: cancelamento pendente, recoroação, desativado no card, estoque lido e botão do administrador, com testes
  - Commit: `fix(api): regras de pedido, cinturão, card e estoque`
  - Verificar: CA-24 a CA-27, CA-30
- [ ] **TASK-003** [REQ-010] Telas: card não salvo, página além do fim, datas antigas e envio do estoque lido
  - Commit: `fix(web): card não salvo, páginas vazias e datas`
  - Verificar: CA-23, CA-27, CA-28, CA-30
- [ ] **TASK-004** [REQ-006, REQ-010] Mensagens em português, teste do OpenAPI e exemplos que faltarem
  - Commit: `docs(api): exemplos, erros e mensagens no Swagger`
  - Verificar: CA-11, CA-29
- [ ] **TASK-005** [REQ-004] Contraste do vermelho em texto, borda dos campos e foco visível (tema)
  - Commit: `fix(web): contraste e foco visível`
  - Verificar: CA-09, CA-17, CA-18
- [ ] **TASK-006** [REQ-004] Pular para o conteúdo, título por página e foco na troca de página
  - Commit: `fix(web): navegação por teclado e leitor de tela`
  - Verificar: CA-08, CA-19
- [ ] **TASK-007** [REQ-004] Foco que se perde, anúncios e correções de semântica
  - Commit: `fix(web): foco, avisos e semântica`
  - Verificar: CA-07, CA-20, CA-21
- [ ] **TASK-008** [REQ-003, REQ-004, REQ-005, REQ-008] Roteiro de 360 px, desktop e estados; medição das telas logadas; pendências da fase 6 e ajustes visuais
  - Commit: `fix(web): ajustes de tela`
  - Verificar: CA-05, CA-10, CA-14, CA-15, CA-22
- [ ] **TASK-009** [REQ-009] Índice da busca por nome
  - Commit: `perf(banco): índice da busca por nome`
  - Verificar: CA-16
- [ ] **TASK-010** [REQ-007] Modelo lógico, DER, README e conserto da spec 005
  - Commit: `docs: modelo lógico e README final`
  - Verificar: CA-12, CA-13, CA-31
- [ ] **TASK-012** [REQ-011] Workflow do GitHub Actions com PostgreSQL e pytest
  - Commit: `ci: testes da API no GitHub Actions`
  - Verificar: CA-32
- [ ] **TASK-011** [todos] Teste em celular real e com leitor de tela (autor) e registro da verificação
  - Commit: `docs: verificação da fase 7`
  - Verificar: CA-06 e todo critério com prova registrada

## Prova de cada critério de aceite

Preenchida durante a fase.
