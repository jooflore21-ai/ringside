# 003 — Tarefas

Implementa a [spec](spec.md) seguindo o [desenho](design.md). Uma tarefa por commit, na ordem.

- [x] **TASK-001** [REQ-001 a REQ-004, NFR-002, NFR-003, NFR-006] Schema, repositório, serviço e rotas públicas, com testes
  - Commit: `feat(vitrine): listagem pública e detalhe do produto`
  - Verificar: CA-01 a CA-07 e CA-13; `pytest` completo
- [x] **TASK-002** [REQ-005, REQ-007, NFR-001, NFR-004] Catálogo: `CardProduto`, `FiltrosCatalogo`, `ImagemProduto` e tela inicial
  - Commit: `feat(web): catálogo com busca, filtro e paginação`
  - Verificar: CA-08, CA-09 e CA-12 em 360 px e em tela larga
- [x] **TASK-003** [REQ-006, REQ-007, NFR-001, NFR-004] Tela de detalhe e botão de adicionar ao carrinho
  - Commit: `feat(web): detalhe do produto e adicionar ao carrinho`
  - Verificar: CA-10 a CA-12 em 360 px
- [x] **TASK-004** [todos] Registro da verificação e índice das specs no README
  - Commit: `docs: verificação da fase 3`
  - Verificar: todo critério com prova registrada abaixo

## Prova de cada critério de aceite

Preenchida durante a implementação.

| Critério | Prova | Situação |
| --- | --- | --- |
| CA-01 | `test_vitrine.py::test_ca01_*` e `test_rn01_*` (só ativos de categoria ativa; sem `ativo` e `criado_em`) | Verificado |
| CA-02 | `test_vitrine.py::test_ca02_*` e `test_nfr002_*` (páginas, além do fim, 422 em `tamanho=51`, `tamanho=0`, `pagina=0`) | Verificado |
| CA-03 | `test_vitrine.py::test_ca03_*` (maiúsculas, meio do nome, branco) | Verificado |
| CA-04 | `test_vitrine.py::test_ca04_*` (acentos nos dois lados, `%`, `_`, `\`, `100%` literal, caractere nulo) | Verificado |
| CA-05 | `test_vitrine.py::test_ca05_*` (categoria, combinação com busca, inexistente e inativa vazias) | Verificado |
| CA-06 | `test_vitrine.py::test_ca06_detalhe_de_produto_ativo` | Verificado |
| CA-07 | `test_vitrine.py::test_ca07_*` (inexistente e inativo 404, inclusive para o admin; ids absurdos 422) | Verificado |
| CA-08 | Roteiro a 360 px e em tela larga: lista com busca, filtro e paginação, esgotado marcado, "15 produtos" anunciado | Verificado |
| CA-09 | Roteiro: URL reflete os filtros (`?busca=gaucho`), recarregar e abrir `?busca=corvo&categoria=2&pagina=2` restauram a tela, "Limpar filtros" zera a URL | Verificado |
| CA-10 | Roteiro: detalhe com estoque, botão adiciona e o cabeçalho passa a "Carrinho com 2 itens" | Verificado |
| CA-11 | Roteiro: produto esgotado com botão desabilitado; produto de estoque 2 com os 2 no carrinho mostra o aviso de limite | Verificado |
| CA-12 | Roteiro: API parada mostra "Não foi possível falar com o servidor." e "Tentar de novo" recupera; busca sem resultado mostra "Nenhum produto encontrado"; `/produtos/9999` e `/produtos/99999999999` mostram "Produto não encontrado" | Verificado |
| CA-13 | `test_vitrine.py::test_ca13_*` (visitante, cliente e administrador recebem o mesmo) | Verificado |

Também cobertos: NFR-003 (`test_nfr003_*`: 2 consultas para a lista, qualquer que seja o número de produtos), NFR-005 (`test_nfr005_*`) e 360 px sem rolagem horizontal (largura do documento igual à da tela).
