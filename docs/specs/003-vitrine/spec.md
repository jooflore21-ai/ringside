# 003 — Vitrine: catálogo público e detalhe do produto

**Requisitos:** RF05 e RF06. **Branch:** `feature/vitrine` (a partir da `main`, depois da fase 2).
**Versão:** 1.0. **Status:** aprovada em 2026-12-02.

## Objetivo

Qualquer visitante, sem conta, encontra produtos pelo celular: lista a loja, busca pelo nome, filtra por categoria, navega pelas páginas e abre o detalhe de um produto para adicioná-lo ao carrinho.

## Atores

| Ator | O que faz aqui |
| --- | --- |
| Visitante e cliente | Veem o catálogo, buscam, filtram, abrem o detalhe e adicionam ao carrinho |
| Administrador | Vê a mesma vitrine que os demais; a visão com inativos continua em `/admin` |

A resposta da vitrine **não muda com o perfil** de quem pede.

## Requisitos funcionais

| Código | Requisito | Critérios |
| --- | --- | --- |
| REQ-001 | `GET /produtos` deve listar apenas produtos ativos, de categorias ativas, com paginação. | CA-01, CA-02 |
| REQ-002 | A lista deve aceitar busca pelo nome, sem diferenciar maiúsculas nem acentos. | CA-03, CA-04 |
| REQ-003 | A lista deve aceitar filtro por categoria e combiná-lo com a busca. | CA-05 |
| REQ-004 | `GET /produtos/{id}` deve mostrar o produto completo e responder 404 para produto inexistente ou inativo. | CA-06, CA-07 |
| REQ-005 | A tela inicial deve mostrar o catálogo com busca, filtro e paginação, mantidos na URL. | CA-08, CA-09 |
| REQ-006 | A tela de detalhe deve mostrar os dados completos, indicar produto esgotado e permitir adicionar ao carrinho. | CA-10, CA-11 |
| REQ-007 | Toda tela deve tratar carregamento, erro, lista vazia e produto não encontrado. | CA-12 |

## Requisitos não funcionais

| Código | Requisito | Como medir |
| --- | --- | --- |
| NFR-001 | Telas usáveis em 360 px | Sem rolagem horizontal; alvos de toque de 44 px |
| NFR-002 | Resposta com no máximo 50 itens | Teste automatizado do limite |
| NFR-003 | Sem consulta extra por produto | Categoria vem na mesma consulta da lista |
| NFR-004 | Acessibilidade básica | `label` na busca e no filtro; `alt` nas imagens; resultado anunciado a leitores de tela; tudo alcançável pelo teclado |
| NFR-005 | Rotas documentadas | Exemplos e erros visíveis em `/docs` |
| NFR-006 | Busca segura | `%`, `_` e `\` digitados pela pessoa valem como texto, nunca como curinga |

## Regras de negócio

| Regra | Descrição |
| --- | --- |
| RN-01 | Só aparece na vitrine o produto com `ativo = true` **e** categoria com `ativo = true`. Produto inativo responde 404 no detalhe, mesmo para o administrador. |
| RN-02 | `busca`: opcional, sem espaços nas pontas, até 100 caracteres; em branco equivale a não buscar. Procura o texto em qualquer parte do nome. |
| RN-03 | A busca ignora maiúsculas e acentos (`gaucho` encontra `Gaúcho de Aço`). |
| RN-04 | `categoria`: opcional, id da categoria. Categoria inexistente ou inativa devolve lista vazia (200), não erro. |
| RN-05 | `pagina` começa em 1; `tamanho` padrão 12, de 1 a 50. Página além do fim devolve `itens` vazio com o `total` correto. |
| RN-06 | Ordem fixa: nome (sem diferenciar maiúsculas), depois id. |
| RN-07 | Produto com estoque 0 **continua** na lista, marcado "Esgotado", e não pode ser adicionado ao carrinho. |
| RN-08 | A quantidade a adicionar vai de 1 até o estoque; somando o que já está no carrinho, nunca passa do estoque. O servidor confere de novo ao fechar o pedido (fase 4). |
| RN-09 | Os filtros da tela ficam na URL (`?busca=&categoria=&pagina=`), para voltar, recarregar e compartilhar. Mudar busca ou categoria volta à página 1. |
| RN-10 | Produto sem imagem mostra um espaço reservado com a inicial do nome. |

## Critérios de aceite

| Código | Dado / quando | Então |
| --- | --- | --- |
| CA-01 | `GET /produtos` sem login | 200 com `{itens, total, pagina, tamanho}`; nenhum produto inativo nem de categoria inativa; sem os campos `ativo` e `criado_em` |
| CA-02 | Mais produtos que o `tamanho` | Paginação correta; `tamanho=51`, `tamanho=0` e `pagina=0` dão 422 com o campo |
| CA-03 | `busca=camiseta` e `busca=CAMISETA` | Mesmo resultado: só nomes que contêm o texto |
| CA-04 | `busca=gaucho` | Encontra `Camiseta Gaúcho de Aço`; `busca=%` ou `busca=_` não casam com tudo |
| CA-05 | `categoria=2&busca=corvo` | Só produtos da categoria 2 cujo nome contém "corvo"; categoria inexistente ou inativa: `itens` vazio e `total` 0 |
| CA-06 | `GET /produtos/{id}` de produto ativo | 200 com descrição, preço, estoque, imagem e categoria |
| CA-07 | Produto inexistente, inativo ou de categoria inativa; id fora da faixa | 404; id absurdo (`0`, `99999999999`) 422 |
| CA-08 | Abrir `/` | Lista com busca, filtro de categoria e paginação; esgotados marcados; resultado anunciado ("12 produtos") |
| CA-09 | Digitar na busca, escolher categoria, trocar de página, recarregar | A URL reflete os filtros e a tela volta igual ao recarregar; mudar filtro volta à página 1 |
| CA-10 | Detalhe de produto com estoque | Mostra os dados e o botão "Adicionar ao carrinho"; o contador do cabeçalho sobe |
| CA-11 | Detalhe de produto esgotado, ou com todo o estoque já no carrinho | Indica "Esgotado" (ou aviso de limite) e o botão fica desabilitado |
| CA-12 | API fora do ar, lista vazia, produto inexistente | Mensagem de erro com "Tentar de novo"; "Nenhum produto encontrado" com "Limpar filtros"; página de não encontrado com volta ao catálogo |
| CA-13 | A mesma consulta feita como visitante, cliente e administrador | Respostas idênticas |

## Fora do escopo

- Carrinho (tela, persistência, totais) e pedido: fase 4. Aqui só o botão que adiciona ao estado do carrinho.
- Ordenar por preço, filtro por faixa de preço, busca na descrição.
- Upload de imagem e imagens no seed (o produto usa a URL do administrador ou o espaço reservado).
- Ligação do produto com evento, lutador, facção e cinturão (fase 6).

## Perguntas em aberto

Nenhuma. Decididas em 2026-12-02: a busca ignora acentos (via `translate()`), produtos esgotados aparecem marcados na lista e o celular usa uma coluna com cartão horizontal.
