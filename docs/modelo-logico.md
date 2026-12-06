# Modelo de dados do Ringside

PostgreSQL 16, criado exclusivamente por migrations do Alembic (`0001` a `0007`). Valores monetários em
`NUMERIC(10,2)`; datas com fuso (`TIMESTAMP WITH TIME ZONE`). Núcleo exigido pelo trabalho: `usuario`,
`categoria`, `produto`, `pedido` e `item_pedido`. As demais tabelas são o tema (wrestling).

## Modelo conceitual (DER)

```mermaid
erDiagram
    categoria ||--o{ produto : "categoria_id"
    cinturao |o--o{ produto : "cinturao_id"
    evento |o--o{ produto : "evento_id"
    faccao |o--o{ produto : "faccao_id"
    lutador |o--o{ produto : "lutador_id"
    usuario ||--o{ pedido : "usuario_id"
    pedido ||--o{ item_pedido : "pedido_id"
    produto ||--o{ item_pedido : "produto_id"
    faccao |o--o{ lutador : "faccao_id"
    cinturao |o--o{ luta : "cinturao_id"
    evento ||--o{ luta : "evento_id"
    luta ||--o{ participante : "luta_id"
    lutador ||--o{ participante : "lutador_id"
    cinturao ||--o{ reinado : "cinturao_id"
    faccao |o--o{ reinado : "faccao_id"
    lutador ||--o{ reinado_lutador : "lutador_id"
    reinado ||--o{ reinado_lutador : "reinado_id"
    usuario {
        integer id PK
        varchar nome
        varchar email
        varchar senha_hash
        varchar papel
        timestamp criado_em
    }
    categoria {
        integer id PK
        varchar nome
        boolean ativo
    }
    produto {
        integer id PK
        varchar nome
        text descricao
        numeric preco
        integer estoque
        varchar imagem_url
        boolean ativo
        integer categoria_id FK
        integer evento_id FK
        integer lutador_id FK
        integer faccao_id FK
        integer cinturao_id FK
        timestamp criado_em
    }
    pedido {
        integer id PK
        integer usuario_id FK
        varchar status
        numeric valor_total
        timestamp cancelamento_solicitado_em
        timestamp criado_em
    }
    item_pedido {
        integer id PK
        integer pedido_id FK
        integer produto_id FK
        integer quantidade
        numeric preco_unitario
    }
    evento {
        integer id PK
        varchar nome
        timestamp data_hora
        varchar local
        text descricao
        boolean ativo
        timestamp criado_em
    }
    lutador {
        integer id PK
        varchar nome_ringue
        varchar alinhamento
        text bio
        varchar foto_url
        boolean ativo
        integer faccao_id FK
        timestamp criado_em
    }
    faccao {
        integer id PK
        varchar nome
        text descricao
        varchar logo_url
        boolean ativo
        timestamp criado_em
    }
    luta {
        integer id PK
        integer evento_id FK
        integer ordem
        varchar tipo
        integer cinturao_id FK
    }
    participante {
        integer luta_id PK,FK
        integer lutador_id PK,FK
        smallint time
    }
    cinturao {
        integer id PK
        varchar nome
        varchar divisao
        text descricao
        varchar imagem_url
        boolean ativo
        timestamp criado_em
    }
    reinado {
        integer id PK
        integer cinturao_id FK
        integer faccao_id FK
        timestamp inicio
        timestamp fim
        boolean interino
        timestamp unificado_em
    }
    reinado_lutador {
        integer reinado_id PK,FK
        integer lutador_id PK,FK
    }
```

## Modelo lógico

### usuario

Pessoas que acessam o sistema, com o papel que define as permissões.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `nome` | VARCHAR(120) | não |  |
| `email` | VARCHAR(254) | não | UNIQUE |
| `senha_hash` | VARCHAR(255) | não |  |
| `papel` | VARCHAR(20) | não | padrão `cliente` |
| `criado_em` | TIMESTAMP WITH TIME ZONE | não | padrão `now()` |

Restrições e índices:

- CHECK `papel IN ('cliente', 'admin')`

### categoria

Agrupa os produtos do catálogo. Desativada em vez de apagada.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `nome` | VARCHAR(80) | não | UNIQUE |
| `ativo` | BOOLEAN | não | padrão `true` |

### produto

Tudo o que é vendido. Os vínculos com evento, lutador, facção e cinturão são opcionais e combináveis.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `nome` | VARCHAR(150) | não |  |
| `descricao` | TEXT | sim |  |
| `preco` | NUMERIC(10, 2) | não |  |
| `estoque` | INTEGER | não | padrão `0` |
| `imagem_url` | VARCHAR(500) | sim |  |
| `ativo` | BOOLEAN | não | padrão `true` |
| `categoria_id` | INTEGER | não | FK `categoria.id`, ON DELETE RESTRICT |
| `evento_id` | INTEGER | sim | FK `evento.id`, ON DELETE RESTRICT |
| `lutador_id` | INTEGER | sim | FK `lutador.id`, ON DELETE RESTRICT |
| `faccao_id` | INTEGER | sim | FK `faccao.id`, ON DELETE RESTRICT |
| `cinturao_id` | INTEGER | sim | FK `cinturao.id`, ON DELETE RESTRICT |
| `criado_em` | TIMESTAMP WITH TIME ZONE | não | padrão `now()` |

Restrições e índices:

- CHECK `estoque >= 0`
- CHECK `preco > 0`
- Índice `ix_produto_categoria_id` (categoria_id)
- Índice `ix_produto_nome` (nome)
- Índice `ix_produto_nome_busca`: GIN de trigramas (`pg_trgm`) sobre o nome sem acento e em minúsculas, para a busca por parte do nome

### pedido

Cabeçalho de uma compra. `cancelamento_solicitado_em` preenchido indica solicitação do cliente aguardando o administrador.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `usuario_id` | INTEGER | não | FK `usuario.id`, ON DELETE RESTRICT |
| `status` | VARCHAR(30) | não | padrão `aguardando_pagamento` |
| `valor_total` | NUMERIC(10, 2) | não |  |
| `cancelamento_solicitado_em` | TIMESTAMP WITH TIME ZONE | sim |  |
| `criado_em` | TIMESTAMP WITH TIME ZONE | não | padrão `now()` |

Restrições e índices:

- CHECK `status IN ('aguardando_pagamento', 'pago', 'enviado', 'entregue', 'cancelado')`
- CHECK `valor_total >= 0`
- Índice `ix_pedido_usuario_id` (usuario_id)

### item_pedido

Itens do pedido. `preco_unitario` guarda o preço do momento da compra.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `pedido_id` | INTEGER | não | FK `pedido.id`, ON DELETE CASCADE |
| `produto_id` | INTEGER | não | FK `produto.id`, ON DELETE RESTRICT |
| `quantidade` | INTEGER | não |  |
| `preco_unitario` | NUMERIC(10, 2) | não |  |

Restrições e índices:

- CHECK `preco_unitario > 0`
- CHECK `quantidade > 0`
- Índice `ix_item_pedido_pedido_id` (pedido_id)

### evento

Show da promoção. Os ingressos são produtos ligados a ele.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `nome` | VARCHAR(150) | não |  |
| `data_hora` | TIMESTAMP WITH TIME ZONE | não |  |
| `local` | VARCHAR(150) | não |  |
| `descricao` | TEXT | sim |  |
| `ativo` | BOOLEAN | não | padrão `true` |
| `criado_em` | TIMESTAMP WITH TIME ZONE | não | padrão `now()` |

### lutador

Lutador, com no máximo uma facção atual.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `nome_ringue` | VARCHAR(100) | não | UNIQUE |
| `alinhamento` | VARCHAR(10) | não | padrão `face` |
| `bio` | TEXT | sim |  |
| `foto_url` | VARCHAR(500) | sim |  |
| `ativo` | BOOLEAN | não | padrão `true` |
| `faccao_id` | INTEGER | sim | FK `faccao.id`, ON DELETE RESTRICT |
| `criado_em` | TIMESTAMP WITH TIME ZONE | não | padrão `now()` |

Restrições e índices:

- CHECK `alinhamento IN ('face', 'heel')`

### faccao

Grupo de lutadores. Pode deter cinturões de duplas.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `nome` | VARCHAR(100) | não | UNIQUE |
| `descricao` | TEXT | sim |  |
| `logo_url` | VARCHAR(500) | sim |  |
| `ativo` | BOOLEAN | não | padrão `true` |
| `criado_em` | TIMESTAMP WITH TIME ZONE | não | padrão `now()` |

### luta

Uma luta do card de um evento, na posição `ordem`. Pode valer um cinturão.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `evento_id` | INTEGER | não | FK `evento.id`, ON DELETE CASCADE |
| `ordem` | INTEGER | não |  |
| `tipo` | VARCHAR(20) | não | padrão `simples` |
| `cinturao_id` | INTEGER | sim | FK `cinturao.id`, ON DELETE RESTRICT |

Restrições e índices:

- CHECK `ordem > 0`
- CHECK `tipo IN ('simples', 'duplas', 'triple_threat')`
- UNIQUE (evento_id, ordem)

### participante

Associativa N:N entre luta e lutador. `time` (1 ou 2) só em lutas de duplas.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `luta_id` | INTEGER | não | PK; FK `luta.id`, ON DELETE CASCADE |
| `lutador_id` | INTEGER | não | PK; FK `lutador.id`, ON DELETE RESTRICT |
| `time` | SMALLINT | sim |  |

Restrições e índices:

- CHECK `time IN (1, 2)`

### cinturao

Título disputado, de simples ou de duplas.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `nome` | VARCHAR(100) | não | UNIQUE |
| `divisao` | VARCHAR(10) | não | padrão `simples` |
| `descricao` | TEXT | sim |  |
| `imagem_url` | VARCHAR(500) | sim |  |
| `ativo` | BOOLEAN | não | padrão `true` |
| `criado_em` | TIMESTAMP WITH TIME ZONE | não | padrão `now()` |

Restrições e índices:

- CHECK `divisao IN ('simples', 'duplas')`

### reinado

Período de um campeão. `fim` nulo é reinado em aberto; pode haver um indiscutível e um interino.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `id` | INTEGER | não | PK |
| `cinturao_id` | INTEGER | não | FK `cinturao.id`, ON DELETE RESTRICT |
| `faccao_id` | INTEGER | sim | FK `faccao.id`, ON DELETE RESTRICT |
| `inicio` | TIMESTAMP WITH TIME ZONE | não |  |
| `fim` | TIMESTAMP WITH TIME ZONE | sim |  |
| `interino` | BOOLEAN | não | padrão `false` |
| `unificado_em` | TIMESTAMP WITH TIME ZONE | sim |  |

Restrições e índices:

- CHECK `fim IS NULL OR fim >= inicio`
- Índice único `uq_reinado_atual_por_cinturao` (cinturao_id) onde `fim IS NULL AND (NOT interino OR unificado_em IS NOT NULL)`
- Índice único `uq_reinado_interino_por_cinturao` (cinturao_id) onde `fim IS NULL AND interino AND unificado_em IS NULL`

### reinado_lutador

Associativa N:N: quem segurava o cinturão naquele reinado.

| Coluna | Tipo | Nulo | Chave e padrão |
| --- | --- | --- | --- |
| `reinado_id` | INTEGER | não | PK; FK `reinado.id`, ON DELETE CASCADE |
| `lutador_id` | INTEGER | não | PK; FK `lutador.id`, ON DELETE RESTRICT |

Restrições e índices:

- Índice `ix_reinado_lutador_lutador_id` (lutador_id)

## Decisões de modelagem

| Decisão | Motivo |
| --- | --- |
| `NUMERIC(10,2)` para dinheiro | `FLOAT` é binário e não representa centavos exatamente; somas acumulam erro |
| `item_pedido.preco_unitario` | Mudar o preço do produto não altera pedidos antigos |
| Desativação (`ativo`) em vez de exclusão | Pedidos, cards e histórico de títulos continuam íntegros |
| `ON DELETE RESTRICT` nas referências | O banco recusa apagar o que ainda é usado |
| `ON DELETE CASCADE` em itens, lutas, participantes e campeões | São partes do registro pai e não existem sozinhas |
| Carrinho fora do banco | Vive no navegador (`localStorage`): o visitante monta sem conta, e preço, total e estoque são recalculados no servidor ao fechar o pedido |
