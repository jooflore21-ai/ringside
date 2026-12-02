# 002 — Tarefas

Implementa a [spec](spec.md) seguindo o [desenho](design.md). Uma tarefa por commit, na ordem.

- [x] **TASK-001** [REQ-001, REQ-002, REQ-003] Schemas, repositório e serviço de categorias
  - Commit: `feat(categorias): regras de categorias com nome único e desativação`
  - Verificar: `pytest tests/test_categorias.py` (regras de serviço)
- [x] **TASK-002** [REQ-001, REQ-002, REQ-003, REQ-004, REQ-007, NFR-004] Rotas de categorias e testes
  - Commit: `feat(categorias): rotas públicas e administrativas`
  - Verificar: CA-01 a CA-04 e CA-10
- [x] **TASK-003** [REQ-005, REQ-006] Schemas, repositório e serviço de produtos
  - Commit: `feat(produtos): regras de produtos`
  - Verificar: CA-06 a CA-09 no serviço
- [x] **TASK-004** [REQ-004, REQ-005, REQ-006, REQ-007, NFR-004, NFR-005] Rotas de produtos e testes
  - Commit: `feat(produtos): rotas administrativas com paginação`
  - Verificar: CA-05 a CA-10; `pytest` completo
- [x] **TASK-005** [REQ-002, REQ-003, REQ-004, REQ-008, NFR-001, NFR-002, NFR-003] Área admin e tela de categorias
  - Commit: `feat(web): administração de categorias`
  - Verificar: CA-11 a CA-13 em 360 px e pelo teclado
- [x] **TASK-006** [REQ-004, REQ-005, REQ-006, REQ-008, NFR-001, NFR-002, NFR-003] Lista e formulário de produtos
  - Commit: `feat(web): administração de produtos`
  - Verificar: CA-11 e CA-13 em 360 px e em tela larga
- [x] **TASK-007** [todos] Registro da verificação e índice das specs no README
  - Commit: `docs: verificação da fase 2`
  - Verificar: todo critério com prova registrada abaixo

## Prova de cada critério de aceite

Preenchida durante a implementação.

| Critério | Prova | Situação |
| --- | --- | --- |
| CA-01 | `test_categorias.py::test_ca01_lista_publica_so_com_ativas_em_ordem_alfabetica` | Verificado |
| CA-02 | `test_categorias.py::test_ca02_*` | Verificado |
| CA-03 | `test_categorias.py::test_ca03_*` (409 por maiúsculas, renomear, corrida; 422 de nome) e tela: erro 409 no campo | Verificado |
| CA-04 | `test_categorias.py::test_ca04_*` (204, some da lista pública, 409 com produto ativo, reativar) e tela: 409 no diálogo | Verificado |
| CA-05 | `test_produtos.py::test_ca05_*` e `test_nfr005_*` (inativos incluídos, total, páginas, máximo de 50) | Verificado |
| CA-06 | `test_produtos.py::test_ca06_*` (preço `"79.90"`, `0.10` sem perda) e criação pela tela | Verificado |
| CA-07 | `test_produtos.py::test_ca07_*` (24 valores inválidos em 422 no campo; categoria inexistente 422, inativa 409) | Verificado |
| CA-08 | `test_produtos.py::test_ca08_editar_preserva_o_vinculo_com_evento` | Verificado |
| CA-09 | `test_produtos.py::test_ca09_*` e desativar/reativar pela tela | Verificado |
| CA-10 | `test_categorias.py` e `test_produtos.py::test_ca10_*` (401 sem token e 403 como cliente, sem alterar dados) | Verificado |
| CA-11 | Roteiro em 360 px: envio vazio mostra os erros, foco no primeiro campo, preço/estoque/URL inválidos, 409 e 422 da API no campo | Verificado |
| CA-12 | Roteiro: token inválido durante o uso leva ao login com o aviso "Sua sessão expirou" (corrigido nesta fase: o aviso não aparecia) | Verificado |
| CA-13 | Roteiro: desativar categoria e produto abre confirmação | Verificado |

Pendente de conferência visual em tela larga (tabela a partir de `md`), feita pelo usuário.
