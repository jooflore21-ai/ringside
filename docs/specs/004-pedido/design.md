# 004 — Desenho técnico

Como a [spec](spec.md) será cumprida. **Nenhuma migration nova:** `pedido`, `item_pedido` e os `CHECK` já existem (`valor_total >= 0`, `quantidade > 0`, `preco_unitario > 0`, `estoque >= 0`).

## Contrato da API

| Método e rota | Acesso | Sucesso | Erros | Requisito |
| --- | --- | --- | --- | --- |
| `POST /pedidos` | Cliente | 201 `PedidoSaida` | 401, 403, 409, 422 | REQ-004 a REQ-007 |

`GET /pedidos/meus`, `GET /pedidos` e `PATCH /pedidos/{id}/status` são da fase 5.

### Entrada e saída

- `PedidoEntrada`: `itens` (1 a 50) de `{produto_id, quantidade}`. `extra="forbid"` nos dois níveis. Validador recusa `produto_id` repetido, apontando `itens`.
- `PedidoSaida`: `id`, `status`, `valor_total` (texto com 2 casas), `criado_em`, `itens: [{produto_id, nome, quantidade, preco_unitario, subtotal}]`.
- **409** (Problem Details, tipo `estoque-insuficiente`), com o campo extra `itens`:

```json
{
  "type": "/erros/estoque-insuficiente",
  "title": "Estoque insuficiente",
  "status": 409,
  "detail": "Alguns itens não puderam ser atendidos. Nenhum pedido foi criado.",
  "instance": "/pedidos",
  "itens": [
    {"produto_id": 1, "nome": "Ringside — Noite do Ringside", "motivo": "estoque_insuficiente", "solicitado": 3, "disponivel": 2},
    {"produto_id": 99, "nome": null, "motivo": "indisponivel", "solicitado": 1, "disponivel": 0}
  ]
}
```

`ErroDominio.extras()` (fase 2) leva a lista; `EstoqueInsuficiente` passa a recebê-la.

## Camadas

| Camada | Arquivos |
| --- | --- |
| Rotas | `api/rotas/rotas_pedidos.py` |
| Serviço | `servicos/pedidos.py` |
| Repositórios | `repositorios/pedidos.py` (criar pedido e itens), `repositorios/produtos.py` (`travar_para_compra`) |
| Schemas | `schemas/pedido.py` |
| Dependência | `exige_cliente` em `api/dependencias.py` (401 sem token, 403 para outro papel) |
| Testes | `tests/test_pedidos.py` (serviço, rota e concorrência) |

## Fluxo do serviço (`pedidos.fechar`)

1. Entrada já validada pelo Pydantic (limites, repetidos, campos extras).
2. `travar_para_compra`: `SELECT produto JOIN categoria WHERE id IN (...) ORDER BY id FOR UPDATE OF produto`. A ordem fixa por id evita *deadlock* entre dois pedidos que cruzam os mesmos produtos (NFR-006).
3. Para cada item pedido, na ordem recebida, monta o problema se o produto não veio (`indisponivel`), está inativo ou em categoria inativa (`indisponivel`), ou tem `estoque < quantidade` (`estoque_insuficiente`, com `disponivel`). Se houver qualquer problema: `rollback` e `EstoqueInsuficiente` com a lista inteira.
4. Calcula `subtotal = preco × quantidade` e o total em `Decimal`. Total acima de 99999999,99: `DadoInvalido("itens", ...)`.
5. Cria `Pedido` (status `aguardando_pagamento`) e `ItemPedido` com o preço lido sob trava; baixa `produto.estoque -= quantidade`; um único `commit`.
6. Qualquer exceção inesperada: `rollback`; nada fica gravado.

## Decisões

| Decisão | Motivo |
| --- | --- |
| `SELECT ... FOR UPDATE` em vez de `UPDATE ... WHERE estoque >= q` item a item | Permite conferir todos os itens antes de mudar qualquer um e devolver a lista completa no 409, mantendo tudo-ou-nada |
| Ordem de trava por id, resposta na ordem do pedido | Sem deadlock; mensagem previsível |
| Preço lido **dentro** da trava | O preço gravado é o do mesmo instante da baixa |
| 409 também para produto inativo ou inexistente | O pedido era válido ao ser montado; o estado da loja mudou. 422 fica para entrada malformada |
| `exige_cliente` separado de `exige_admin` | Papel vem do banco, como na fase 1 |
| Carrinho no `localStorage`, sem rotas | RN-01; o servidor é a autoridade |
| O front confere o carrinho com N chamadas `GET /produtos/{id}` em paralelo (até 20) | Evita criar rota em lote só para isso; limite de 20 produtos mantém o custo baixo |

## Front-end

### Carrinho (`CarrinhoContext`)

- Estado `itens: [{produto, quantidade}]`, lido do `localStorage` (`ringside.carrinho.v1`) na criação, com validação do formato; gravado a cada mudança.
- Operações existentes (`adicionar`, `alterar`, `remover`, `limpar`) ganham o limite de 20 produtos e `atualizarProdutos(lista)` (substitui a cópia dos produtos e ajusta quantidade ao estoque novo, devolvendo o que mudou).
- Esvazia só em `limpar()` (pedido fechado).

### Telas (mobile first)

| Rota | Tela |
| --- | --- |
| `/carrinho` | `Carrinho`: itens, resumo, "Finalizar pedido" |
| `/pedido/confirmado` | `PedidoConfirmado`: recebe o pedido por `state`; sem `state`, volta ao catálogo |

```
360 px                               a partir de md (900 px)
┌──────────────────────────┐         ┌───────────────────────────────┬───────────────┐
│ Carrinho                 │         │ Carrinho                      │ Resumo        │
│ ┌──────────────────────┐ │         │ ┌───────────────────────────┐ │ 3 itens       │
│ │[img] Camiseta Corvo  │ │         │ │[img] Camiseta Corvo  [-2+]│ │ Total R$ 169  │
│ │ R$ 79,90   [−] 2 [+] │ │         │ └───────────────────────────┘ │ [Finalizar]   │
│ │ Subtotal R$ 159,80 🗑│ │         │ ┌───────────────────────────┐ │               │
│ └──────────────────────┘ │         │ │ ...                       │ │               │
│ Total        R$ 169,70   │         │ └───────────────────────────┘ │               │
│ [   Finalizar pedido   ] │         └───────────────────────────────┴───────────────┘
└──────────────────────────┘
```

- Ao abrir: carrega do `localStorage`, mostra na hora e, em segundo plano, confere cada item com a API. Avisos por item (`Alert`) para preço alterado, quantidade ajustada e indisponível. Falha de rede: aviso geral e "Tentar de novo", sem apagar nada.
- "Finalizar pedido": sem login, vai a `/login` com `state.de = '/carrinho'` (o login já volta para lá). Logado como cliente, envia `{itens}`; em 201, `limpar()` e navega para a confirmação; em 409, lê `itens` do problema, atualiza as cópias (nome e `disponivel` do 409 viram o novo limite) e mostra um `Alert` por item. Administrador vê o aviso de que só clientes compram, em vez do botão.
- Peças: `ItemCarrinho` (imagem, nome, preço, seletor de quantidade com `−`/`+` de 44 px e `aria-label`, remover), `ResumoPedido` (total e botão), `SeletorQuantidade` (extraído da tela de detalhe e reaproveitado), além de `ImagemProduto`, `EstadoRequisicao` e `formatarPreco`.
