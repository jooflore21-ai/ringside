# 003 — Desenho técnico

Como a [spec](spec.md) será cumprida. **Nenhuma migration nova.** As rotas públicas ficam num roteador próprio, sem dependência de login; o roteador de escrita do administrador (`/produtos`, fase 2) continua exigindo `exige_admin` e não é tocado.

## Contrato da API

| Método e rota | Acesso | Sucesso | Erros | Requisito |
| --- | --- | --- | --- | --- |
| `GET /produtos?busca=&categoria=&pagina=&tamanho=` | Público | 200 `{itens, total, pagina, tamanho}` | 422 | REQ-001 a REQ-003 |
| `GET /produtos/{id}` | Público | 200 | 404, 422 | REQ-004 |

`GET /produtos/{id}` (público) e `PUT`/`DELETE /produtos/{id}` (administrador) convivem no mesmo caminho: o método decide. Um teste garante que o `GET` continua público e que `PUT` e `DELETE` continuam exigindo administrador.

### Parâmetros e saída

- `busca`: texto, até 100 caracteres. `categoria`: inteiro de 1 a 2147483647 (maior vira 422, não erro do banco). `pagina` (≥ 1) e `tamanho` (1 a 50, padrão 12) reaproveitam `schemas/paginacao.py` da fase 2, com o padrão da vitrine.
- `ProdutoPublico`: `id`, `nome`, `descricao`, `preco` (texto com 2 casas), `estoque`, `imagem_url`, `categoria: {id, nome}`. Sem `ativo` nem `criado_em`.
- O front calcula "esgotado" por `estoque == 0`.

## Camadas

| Camada | Arquivos |
| --- | --- |
| Rotas | `api/rotas/rotas_vitrine.py` |
| Serviço | `servicos/vitrine.py` (404 de produto invisível) |
| Repositório | `repositorios/produtos.py` (acrescenta `listar_vitrine` e `buscar_visivel`) |
| Schemas | `schemas/produto.py` (acrescenta `ProdutoPublico`) |
| Testes | `tests/test_vitrine.py` |

## Decisões

| Decisão | Motivo |
| --- | --- |
| Filtro `produto.ativo AND categoria.ativo` na consulta, com `JOIN` e carregamento da categoria na mesma query | RN-01 vale mesmo se um dado inconsistente escapar; sem consulta por produto (NFR-003) |
| Busca com `ILIKE` sobre o nome normalizado: `translate(lower(nome), 'áàâãäéèêëíìîïóòôõöúùûüç', 'aaaaaeeeeiiiiooooouuuuc')` comparado ao termo normalizado em Python da mesma forma | Ignora acento sem extensão `unaccent` nem migration (RN-03) |
| `%`, `_` e `\` do termo são escapados (`ESCAPE '\'`) | NFR-006 |
| O índice `ix_produto_nome` não ajuda em `ILIKE '%x%'`; aceito para o tamanho da loja | Um índice `pg_trgm` exigiria migration e extensão; fica como evolução se o catálogo crescer |
| Categoria inexistente no filtro devolve lista vazia | Filtrar por algo sem produtos não é erro do cliente |
| Rota pública sem `Depends` de autenticação | A resposta não pode depender do perfil (CA-13) |
| Detalhe de inativo é 404 também para o administrador | A visão completa já existe em `/admin/produtos/{id}` |

## Telas (mobile first)

| Rota | Tela |
| --- | --- |
| `/` | `Catalogo`: busca, filtro de categoria, lista de `CardProduto`, `Paginacao` |
| `/produtos/:id` | `DetalheProduto`: dados completos, quantidade e "Adicionar ao carrinho" |

```
360 px                               a partir de md (900 px)
┌──────────────────────────┐         ┌─────────────────────────────────────┐
│ [🔍 Buscar produto      ]│         │ [🔍 Buscar produto   ] [Categoria ▾]│
│ [Categoria: Todas      ▾]│         │ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ │
│ 15 produtos              │         │ │ img  │ │ img  │ │ img  │ │ img  │ │
│ ┌──────────────────────┐ │         │ │ nome │ │ nome │ │ nome │ │ nome │ │
│ │[img] Camiseta Corvo  │ │         │ │ R$ ..│ │ R$ ..│ │ R$ ..│ │ R$ ..│ │
│ │ Camisetas  R$ 79,90  │ │         │ └──────┘ └──────┘ └──────┘ └──────┘ │
│ └──────────────────────┘ │         │            ‹ 1 de 2 ›               │
│        ‹ 1 de 2 ›        │         └─────────────────────────────────────┘
└──────────────────────────┘
```

- Colunas: 1 no celular (cartão horizontal com miniatura de 96 px), 2 em `sm`, 3 em `md`, 4 em `lg`.
- Estado dos filtros na URL com `useSearchParams`. A busca é enviada 400 ms depois da última tecla; trocar busca ou categoria zera `pagina`.
- Peças: `CardProduto` (cartão inteiro é um link, com nome acessível), `FiltrosCatalogo`, `ImagemProduto` (imagem com `alt` ou espaço reservado com a inicial), além de `Paginacao`, `EstadoRequisicao`, `useCarregar` e `formatarPreco` da fase 2.
- `DetalheProduto`: imagem grande, nome, categoria, preço, descrição, aviso de estoque ("Esgotado" ou "Restam N"), seletor de quantidade (−, número, +, alvos de 44 px) e botão. Adicionar usa `CarrinhoContext.adicionar`, que já limita ao estoque; a tela mostra aviso quando o limite é atingido e a confirmação "Adicionado ao carrinho".
- A tela provisória `Inicio` (chips de saúde da API) é substituída pelo catálogo.
