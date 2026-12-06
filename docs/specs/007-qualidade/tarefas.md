# 007 — Tarefas

Implementa a [spec](spec.md) seguindo o [desenho](design.md). Uma tarefa por commit, na ordem.

- [x] **TASK-001** [REQ-001, REQ-002] Subida do zero, seed, segredos e CORS; corrigir o que falhar
  - Commit: `fix: subida do zero e segurança`
  - Verificar: CA-01 a CA-04
- [x] **TASK-002** [REQ-010] Regras na API: cancelamento pendente, recoroação, desativado no card, estoque lido e botão do administrador, com testes
  - Commit: `fix(api): regras de pedido, cinturão, card e estoque`
  - Verificar: CA-24 a CA-27, CA-30
- [x] **TASK-003** [REQ-010] Telas: card não salvo, página além do fim, datas antigas e envio do estoque lido
  - Commit: `fix(web): card não salvo, páginas vazias e datas`
  - Verificar: CA-23, CA-27, CA-28, CA-30
- [x] **TASK-004** [REQ-006, REQ-010] Mensagens em português, teste do OpenAPI e exemplos que faltarem
  - Commit: `docs(api): exemplos, erros e mensagens no Swagger`
  - Verificar: CA-11, CA-29
- [x] **TASK-005** [REQ-004] Contraste do vermelho em texto, borda dos campos e foco visível (tema)
  - Commit: `fix(web): contraste e foco visível`
  - Verificar: CA-09, CA-17, CA-18
- [x] **TASK-006** [REQ-004] Pular para o conteúdo, título por página e foco na troca de página
  - Commit: `fix(web): navegação por teclado e leitor de tela`
  - Verificar: CA-08, CA-19
- [x] **TASK-007** [REQ-004] Foco que se perde, anúncios e correções de semântica
  - Commit: `fix(web): foco, avisos e semântica`
  - Verificar: CA-07, CA-20, CA-21
- [ ] **TASK-008** [REQ-003, REQ-004, REQ-005, REQ-008] Roteiro de 360 px, desktop e estados; medição das telas logadas; pendências da fase 6 e ajustes visuais
  - Commit: `fix(web): ajustes de tela`
  - Verificar: CA-05, CA-10, CA-14, CA-15, CA-22
- [x] **TASK-009** [REQ-009] Índice da busca por nome
  - Commit: `perf(banco): índice da busca por nome`
  - Verificar: CA-16
- [x] **TASK-010** [REQ-007] Modelo lógico, DER, README e conserto da spec 005
  - Commit: `docs: modelo lógico e README final`
  - Verificar: CA-12, CA-13, CA-31
- [x] **TASK-012** [REQ-011] Workflow do GitHub Actions com PostgreSQL e pytest
  - Commit: `ci: testes da API no GitHub Actions`
  - Verificar: CA-32
- [ ] **TASK-011** [todos] Teste em celular real e com leitor de tela (autor) e registro da verificação
  - Commit: `docs: verificação da fase 7`
  - Verificar: CA-06 e todo critério com prova registrada

## Prova de cada critério de aceite

Verificação de 05/12/2026. A suíte completa (338 testes) e o build do front passaram no GitHub Actions.

| Critério | Prova | Situação |
| --- | --- | --- |
| CA-01, CA-02 | Clone limpo em projeto Compose separado: `/saude`, `/docs` e front com 200; seed com 1 administrador, 3 categorias e 15 produtos, sem duplicar ao reiniciar | Verificado |
| CA-03 | Busca em `git log -p --all`: só os valores de exemplo; nenhum `.env` versionado | Verificado |
| CA-04 | Origem estranha sem cabeçalho de CORS; a do front com ele | Verificado |
| CA-05 | Rotas públicas em 360 px e telas do administrador e perfil em 390 px, sem rolagem horizontal nem alvo menor que 44 px | Verificado no celular; 1280 px visto nos prints |
| CA-06 | Celular de verdade | Pendente (autor) |
| CA-07, CA-20 | Remoção no carrinho anunciada, com o foco no título quando esvazia | Verificado em parte; roteiro completo de teclado pendente |
| CA-08, CA-19 | Link "Pular para o conteúdo", título por página e foco no conteúdo na troca de rota | Verificado nas telas públicas |
| CA-09, CA-17, CA-18 | Ajustes no tema; foco dourado visto no navegador | Aplicado; nova medição de contraste pendente |
| CA-10 | Estados cobertos nas fases anteriores | Não repetido nesta fase |
| CA-11, CA-29 | `test_openapi.py` e `test_qualidade.py::test_ca29_*` | Verificado |
| CA-12, CA-13 | `docs/modelo-logico.md` gerado dos modelos; README | Escrito; revisão do autor pendente, `.docx` e `.pdf` não substituídos |
| CA-14 | Pendências de tela da fase 6 | Pendente |
| CA-15 | `docs/ajustes-visuais.md` | Item 1 corrigido; 2 a 4 justificados |
| CA-16 | `test_qualidade.py::test_ca16_*` | Verificado |
| CA-21 | Gaveta, abas, títulos, miniaturas, erro do card e singular | Aplicado; singular e títulos conferidos |
| CA-22 | Telas do administrador e perfil: sem rolagem horizontal, um título por página, alvos de 44 px | Layout verificado; roteiro de teclado pendente |
| CA-23 | Card alterado e “Cancelar”: aparece “Descartar as mudanças no card?”; descartar volta à lista sem salvar | Verificado na tela |
| CA-24 a CA-27 | `test_qualidade.py` | Verificado na API |
| CA-28 | Catálogo, lutadores e pedidos do administrador em página além do fim | Verificado |
| CA-30 | Botão do administrador por teste; data de 2018 no código | Data a conferir na tela |
| CA-31 | Tabela da spec 005 | Verificado |
| CA-32 | Workflow `testes` | Verificado |
