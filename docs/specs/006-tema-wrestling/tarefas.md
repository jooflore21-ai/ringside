# 006 — Tarefas

Implementa a [spec](spec.md) seguindo o [desenho](design.md). Uma tarefa por commit, na ordem; cada commit deixa o sistema funcionando.

- [x] **TASK-001** [REQ-001 a REQ-003, REQ-007] Lutadores e facções: schemas, repositórios, serviços, rotas públicas e de administração, com testes
  - Commit: `feat(tema): lutadores e facções`
  - Verificar: CA-01, CA-05, CA-06, CA-09 a CA-12, CA-19 (lutadores e facções)
- [x] **TASK-002** [REQ-001 a REQ-003, REQ-005, REQ-007] Cinturões e reinados: CRUD, detalhe com histórico, coroar e vagar, com testes
  - Commit: `feat(tema): cinturões e reinados`
  - Verificar: CA-02, CA-07, CA-09 a CA-12, CA-15 a CA-17, CA-19 (cinturões)
- [x] **TASK-003** [REQ-001 a REQ-004, REQ-007] Eventos e card de lutas (`PUT /eventos/{id}/lutas`), com testes
  - Commit: `feat(tema): eventos e card de lutas`
  - Verificar: CA-03, CA-04, CA-08, CA-09 a CA-14, CA-19 (eventos)
- [x] **TASK-004** [REQ-006] Migration 0004 (vários vínculos por produto), vínculos do produto com evento, lutador, facção e cinturão e produtos ligados nos detalhes, com testes
  - Commit: `feat(tema): produtos ligados ao tema`
  - Verificar: CA-18
- [x] **TASK-005** [REQ-008, NFR-001, NFR-002] Navegação (menu no celular) e páginas públicas de lutadores e facções
  - Commit: `feat(web): navegação e páginas de lutadores e facções`
  - Verificar: CA-20, CA-21 em 360 px
- [x] **TASK-006** [REQ-008] Páginas públicas de cinturões e eventos (card de lutas)
  - Commit: `feat(web): páginas de cinturões e eventos`
  - Verificar: CA-21 em 360 px
- [x] **TASK-007** [REQ-003, REQ-006, REQ-008] Administração de lutadores e facções e seletor de vínculo no produto
  - Commit: `feat(web): administração de lutadores e facções`
  - Verificar: CA-21 e CA-18 em 360 px
- [x] **TASK-008** [REQ-004, REQ-005, REQ-008] Administração de cinturões (coroar e vagar) e de eventos (editor do card)
  - Commit: `feat(web): administração de cinturões e eventos`
  - Verificar: CA-21 em 360 px, incluindo coroação e edição do card
- [x] **TASK-010** [REQ-004] Migration 0005 (times), card com times nas duplas e cinturão em qualquer tipo de luta; coroação em duplas sem teto; divisão travada só por reinado; API, telas, seed e testes
  - Commit: `feat(tema): times nas lutas de duplas`
  - Verificar: CA-14, CA-16, CA-22 a CA-24
- [x] **TASK-011** [REQ-009] Migration 0006 e backend do campeão interino (coroar, unificar, encerrar, vagar), com testes
  - Commit: `feat(tema): campeão interino`
  - Verificar: CA-02, CA-25 a CA-29
- [x] **TASK-012** [REQ-008, REQ-009] Telas do campeão interino (públicas e painel do administrador)
  - Commit: `feat(web): campeão interino`
  - Verificar: CA-25 a CA-29 em 360 px
- [ ] **TASK-009** [todos] Registro da verificação e índice das specs no README
  - Commit: `docs: verificação da fase 6`
  - Verificar: todo critério com prova registrada abaixo

## Prova de cada critério de aceite

Backend: suíte completa com 327 testes, todos passando (já com a versão 1.2). Migrations 0005 e 0006 aplicadas no banco de desenvolvimento, com os times da luta de duplas preenchidos. Front-end: `vite build` sem erros. Telas públicas conferidas em 360 px no navegador interno, com os dados do seed.

Telas do administrador exercitadas em 360 px no navegador interno em 04/12/2026, com a sessão de administrador do usuário e registros de teste (desativados ao final):

- **Facção e lutadores:** campo obrigatório vazio, criação, nome repetido (aviso no campo), desativar com confirmação e reativar.
- **Produto:** criado com evento e lutador ao mesmo tempo; reaberto com os dois vínculos.
- **Evento e card:** criação; luta de duplas com Time A e Time B valendo um cinturão de simples; aviso de vaga sem lutador; reordenar, remover e salvar card vazio; página pública "A e B × C e D".
- **Cinturão:** coroar; interino igual ao campeão recusado no campo; coroar interino; unificação com vitória do interino; encerrar interinato; campeão deixa o título com interino (promovido) e sem interino (vago); marcas na lista e na página pública.

**Não exercitado na tela:** coroação em cinturão de duplas (por facção), "Campeão venceu a unificação", edição de um lutador ou facção já salvos e as marcas de interino na ficha do lutador. As regras correspondentes têm teste na API.

| Critério | Prova | Situação |
| --- | --- | --- |
| CA-01 | `test_lutadores.py` (ativos, paginação, busca sem acento, filtros combinados); na tela, busca + alinhamento | Verificado |
| CA-02 | `test_faccoes.py`, `test_cinturoes.py::test_ca02_lista_traz_o_campeao_atual` | Verificado |
| CA-03, CA-04 | `test_eventos.py` (próximos/passados, parâmetro desconhecido), `test_lutadores.py` (422) | Verificado |
| CA-05 a CA-08 | Testes de detalhe das quatro entidades; roteiro em 360 px nas quatro páginas e no "não encontrado" | Verificado |
| CA-09 a CA-12 | Testes de CRUD das quatro entidades | Verificado |
| CA-13, CA-14 | `test_eventos.py` (substituição, card vazio, 11 cards inválidos, 16 lutas) | Verificado |
| CA-15 a CA-17 | `test_cinturoes.py` (coroar, retrato da facção, entradas inválidas, vagar) | Verificado |
| CA-18 | `test_produtos_vinculos.py` (dois vínculos, inexistente, edição); na tela, produto com evento e lutador | Verificado |
| CA-19 | Testes de 401 e 403 nas quatro entidades | Verificado |
| CA-20 | Menu em 360 px com as quatro áreas, itens de 48 px; pelo teclado: Enter abre, Tab percorre, Enter escolhe, Esc fecha e devolve o foco ao botão | Verificado |
| CA-21 | Telas públicas sem rolagem horizontal nem alvo menor que 44 px na área principal; telas do administrador percorridas em 360 px; com a API desligada, a lista de eventos mostra o erro e "Tentar de novo" | Verificado, com as ressalvas acima |
| CA-22 | `test_eventos.py::test_ca22_card_de_duplas_guarda_os_times` e os cards inválidos; editor e página pública na tela | Verificado |
| CA-23 | `test_eventos.py::test_ca23_qualquer_cinturao_vale_em_qualquer_luta` | Verificado |
| CA-24 | `test_cinturoes.py` (divisão livre sem reinado, 409 com reinado) | Verificado |
| CA-25 | `test_interino.py` (dois reinados em aberto); lista, página do cinturão e painel na tela | Verificado |
| CA-26 a CA-29 | `test_interino.py` (recusas, novo interino, unificação com cada vencedor, vagar, encerrar); no painel, os casos listados acima | Verificado (vitória do campeão só na API) |
