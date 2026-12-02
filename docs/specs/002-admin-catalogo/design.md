# 002 — Desenho técnico

Como a [spec](spec.md) será cumprida. **Nenhuma migration nova:** as tabelas `categoria` e `produto` já têm o necessário.

## Contrato da API

| Método e rota | Acesso | Sucesso | Erros | Requisito |
| --- | --- | --- | --- | --- |
| `GET /categorias` | Público | 200 lista | — | REQ-001 |
| `POST /categorias` | Admin | 201 | 401, 403, 409, 422 | REQ-002 |
| `PUT /categorias/{id}` | Admin | 200 | 401, 403, 404, 409, 422 | REQ-002, REQ-003 |
| `DELETE /categorias/{id}` | Admin | 204 (desativa) | 401, 403, 404, 409 | REQ-003 |
| `GET /admin/categorias` | Admin | 200 lista | 401, 403 | REQ-004 |
| `GET /admin/produtos?pagina=&tamanho=` | Admin | 200 `{itens, total, pagina, tamanho}` | 401, 403, 422 | REQ-004, NFR-005 |
| `GET /admin/produtos/{id}` | Admin | 200 | 401, 403, 404 | REQ-005 |
| `POST /produtos` | Admin | 201 | 401, 403, 409, 422 | REQ-005 |
| `PUT /produtos/{id}` | Admin | 200 | 401, 403, 404, 409, 422 | REQ-005, REQ-006 |
| `DELETE /produtos/{id}` | Admin | 204 (desativa) | 401, 403, 404 | REQ-006 |

As listagens do administrador ficam em `/admin/...` para que `GET /produtos` (fase 3) mostre só produtos ativos, sem comportamento diferente por perfil.

### Entradas e saídas

- `CategoriaEntrada`: `nome`, `ativo` (padrão `true`).
- `ProdutoEntrada`: `nome`, `descricao?`, `preco`, `estoque`, `categoria_id`, `imagem_url?`, `ativo` (padrão `true`). Campos desconhecidos são recusados.
- `preco` é `Decimal` no Python e `NUMERIC(10,2)` no banco; no JSON vai como texto (`"49.90"`), sem passar por `float`.
- `ProdutoSaida` acrescenta `id`, `criado_em` e `categoria: {id, nome}`.
- `categoria_id` inexistente: 422 no campo; categoria inativa: 409.

## Camadas

| Camada | Arquivos |
| --- | --- |
| Rotas | `api/rotas/rotas_categorias.py`, `rotas_produtos.py`, `rotas_admin.py` |
| Serviços | `servicos/categorias.py`, `servicos/produtos.py` |
| Repositórios | `repositorios/categorias.py`, `repositorios/produtos.py` |
| Schemas | `schemas/categoria.py`, `schemas/produto.py`, `schemas/paginacao.py` |
| Testes | `tests/test_categorias.py`, `tests/test_produtos.py` |

## Decisões

| Decisão | Motivo |
| --- | --- |
| `exige_admin` (fase 1) em todas as rotas administrativas | A segurança fica no back-end |
| Nome único sem diferenciar maiúsculas conferido no serviço, com o `UNIQUE` como apoio | O índice atual diferencia maiúsculas; numa corrida entre grafias diferentes, as duas passariam. Aceito para um único administrador |
| `PUT` substitui só os campos do formulário | Preserva os vínculos (RN-08) |
| Lista com carregamento antecipado da categoria | Evita uma consulta por produto |
| Produto ativo só em categoria ativa (RN-10): ao criar, mudar de categoria ou reativar, a categoria precisa estar ativa; produto inativo pode ser editado em categoria inativa | Mantém o invariante de que nada ativo fica escondido da loja |
| Preço sempre serializado com 2 casas | `"79.90"` na criação e na listagem |
| Ids na URL e `categoria_id` limitados a INTEGER (1 a 2147483647) | Valor maior viraria erro 500 no banco |
| O estoque é definido pelo valor informado | A concorrência com vendas é tratada na fase 4 |

## Telas (mobile first)

| Rota | Tela |
| --- | --- |
| `/admin` | Atalhos para Categorias e Produtos |
| `/admin/categorias` | Lista; criar e editar em um diálogo (tela cheia no celular) |
| `/admin/produtos` | Lista paginada e botão "Novo produto" |
| `/admin/produtos/novo`, `/admin/produtos/:id` | `FormProduto` |

```
360 px                          a partir de md (900 px)
┌──────────────────────────┐    ┌─────────────────────────────────────┐
│ Produtos        [+ Novo] │    │ Nome  Categoria  Preço  Estoque  ⋯  │
│ ┌──────────────────────┐ │    │ ...   ...        ...    ...      ⋯  │
│ │ Camiseta       Ativo │ │    └─────────────────────────────────────┘
│ │ R$ 79,90 · 20 un.    │ │
│ │ [Editar] [Desativar] │ │
│ └──────────────────────┘ │
│        ‹ 1 de 2 ›        │
└──────────────────────────┘
```

Peças reutilizáveis: `FormProduto`, `Paginacao` (volta a ser usada na fase 3), `DialogoConfirmacao`, `SeloStatus`, além de `EstadoRequisicao` e `useFormulario`.

O preço usa teclado numérico (`inputMode="decimal"`), aceita vírgula e é enviado com ponto.
