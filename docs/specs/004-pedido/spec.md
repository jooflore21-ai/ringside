# 004 — Carrinho e fechamento de pedido

**Requisitos:** RF07 e RF08. **Branch:** `feature/pedido` (a partir da `main`, depois da fase 3).
**Versão:** 1.0. **Status:** aprovada em 2026-12-02.

## Objetivo

O cliente monta um carrinho com produtos da vitrine e fecha o pedido. A API grava o pedido, os itens e a baixa de estoque **numa única transação**: ou tudo é gravado, ou nada. Preço e total são sempre calculados no servidor. Se faltar estoque, a resposta é 409 com a lista do que não deu.

É a cena central da demonstração: dois clientes disputando a última unidade, e só um vence.

## Atores

| Ator | O que faz aqui |
| --- | --- |
| Visitante | Monta o carrinho; ao finalizar, é levado ao login e volta ao carrinho com ele intacto |
| Cliente | Monta o carrinho e fecha o pedido |
| Administrador | Não compra: `POST /pedidos` responde 403 (a loja é vista como cliente de outra conta) |

## Requisitos funcionais

| Código | Requisito | Critérios |
| --- | --- | --- |
| REQ-001 | O carrinho deve permitir adicionar, alterar a quantidade e remover itens, mostrar o total e nunca passar do estoque. | CA-01, CA-02 |
| REQ-002 | O carrinho deve sobreviver a recarregar a página e a entrar na conta. | CA-03 |
| REQ-003 | A tela do carrinho deve conferir com a API o preço e o estoque atuais de cada item e avisar o que mudou. | CA-04, CA-05 |
| REQ-004 | `POST /pedidos` deve criar o pedido e os itens, com o preço atual do produto, e dar baixa no estoque em uma única transação. | CA-06, CA-07 |
| REQ-005 | Se qualquer item não puder ser atendido, nada deve ser gravado e a API deve responder 409 listando todos os itens com problema. | CA-08, CA-09 |
| REQ-006 | Dois pedidos simultâneos pelo mesmo estoque não podem vender mais do que existe. | CA-10 |
| REQ-007 | A API deve recusar entradas inválidas e acesso indevido. | CA-11, CA-12 |
| REQ-008 | Ao fechar o pedido, a tela deve mostrar a confirmação e esvaziar o carrinho; em caso de 409, deve mostrar o que faltou e atualizar o carrinho. | CA-13, CA-14 |

## Requisitos não funcionais

| Código | Requisito | Como medir |
| --- | --- | --- |
| NFR-001 | Telas usáveis em 360 px | Sem rolagem horizontal; alvos de toque de 44 px |
| NFR-002 | Estados de carregamento, erro e carrinho vazio | Roteiro manual |
| NFR-003 | Acessibilidade básica | `label` e nomes acessíveis nos botões de quantidade e remoção; mudanças do carrinho anunciadas; teclado |
| NFR-004 | Rota documentada | Exemplos de pedido, de 409 e de 422 em `/docs` |
| NFR-005 | Valores monetários exatos | `Decimal` e `NUMERIC(10,2)`; `3 × 0,10 = 0,30` em teste |
| NFR-006 | Sem espera infinita nem deadlock | Linhas travadas sempre em ordem de id; teste de concorrência |

## Regras de negócio

| Regra | Descrição |
| --- | --- |
| RN-01 | **O carrinho vive só no front-end**, no `localStorage` do navegador. Justificativa: o visitante pode montá-lo sem conta, não exige tabela nem rotas novas, e nada nele é confiável de qualquer jeito, porque o servidor recalcula preço, total e estoque ao fechar o pedido. Perde-se ao trocar de aparelho, e isso é aceito. |
| RN-02 | O carrinho guarda por item `produto_id`, `quantidade` e uma cópia do produto (nome, preço, estoque, imagem) usada só para exibição. Conteúdo ilegível ou inválido no `localStorage` vale como carrinho vazio. |
| RN-03 | No máximo 20 produtos diferentes no carrinho. A quantidade de cada item vai de 1 até o estoque conhecido. |
| RN-04 | O carrinho **não** é esvaziado ao sair da conta; só ao fechar um pedido com sucesso ou ao remover os itens. |
| RN-05 | O corpo de `POST /pedidos` é `{itens: [{produto_id, quantidade}]}`. Preço, total, status e usuário **nunca** vêm do cliente; campo desconhecido é recusado (422). |
| RN-06 | `itens`: de 1 a 50 linhas, sem `produto_id` repetido (422 no campo). `quantidade`: inteiro de 1 a 2147483647. |
| RN-07 | Só `cliente` fecha pedido. Sem token, 401; administrador, 403. |
| RN-08 | O produto só pode ser comprado se estiver ativo, em categoria ativa e com estoque suficiente (mesma visibilidade da vitrine). Caso contrário o item entra na lista de problemas do 409, com o motivo `estoque_insuficiente` ou `indisponivel`. |
| RN-09 | O pedido nasce com status `aguardando_pagamento`. `preco_unitario` de cada item é o preço do produto **no instante da gravação**; mudar o preço depois não altera o pedido. |
| RN-10 | `valor_total` é a soma de `preco_unitario × quantidade` calculada com `Decimal`. Total acima de 99999999,99 é recusado com 422 no campo `itens`, em vez de estourar o banco. |
| RN-11 | A baixa de estoque é atômica: as linhas dos produtos são travadas (`SELECT ... FOR UPDATE`) em ordem de id, conferidas e atualizadas na mesma transação. O `CHECK (estoque >= 0)` do banco continua como última barreira. |
| RN-12 | O 409 lista **todos** os itens com problema, não só o primeiro, cada um com `produto_id`, `nome` (quando existir), `motivo`, `solicitado` e `disponivel`. O banco fica exatamente como estava. |
| RN-13 | Os dados de um produto no pedido (nome) vêm do cadastro atual; o histórico (fase 5) mostra o nome vigente. Só o preço é congelado. |
| RN-14 | Clicar duas vezes em "Finalizar pedido" não cria dois pedidos: o botão fica desabilitado enquanto a requisição está em andamento. |

## Critérios de aceite

| Código | Dado / quando | Então |
| --- | --- | --- |
| CA-01 | Adicionar um produto, alterar a quantidade e remover | Total e contador do cabeçalho acompanham; um item novo entra com quantidade 1 |
| CA-02 | Tentar passar da quantidade em estoque | O botão de aumentar é desabilitado no limite; somar o que já está no carrinho nunca passa do estoque |
| CA-03 | Recarregar a página, ou entrar na conta, com itens no carrinho | O carrinho continua igual; `localStorage` ilegível vira carrinho vazio, sem erro |
| CA-04 | Abrir o carrinho com preço alterado, estoque menor ou produto retirado da loja | Aviso por item: preço mudou, quantidade ajustada ao estoque, ou item indisponível; indisponível impede finalizar até ser removido |
| CA-05 | Abrir o carrinho com a API fora do ar | Mostra os itens guardados, com aviso de que não foi possível conferir, e "Tentar de novo" |
| CA-06 | `POST /pedidos` válido como cliente | 201 com `{id, status: "aguardando_pagamento", valor_total, criado_em, itens: [{produto_id, nome, quantidade, preco_unitario, subtotal}]}` e estoque reduzido |
| CA-07 | Preço do produto muda depois do pedido | O `preco_unitario` gravado não muda; `3 × 0,10` dá `0.30` |
| CA-08 | Um item sem estoque, ou inativo, ou inexistente | 409 com a lista de problemas; nenhum pedido, nenhum item, nenhuma baixa (nem dos itens que tinham estoque) |
| CA-09 | Vários itens com problema | Todos aparecem na lista, cada um com `motivo`, `solicitado` e `disponivel` |
| CA-10 | Duas requisições ao mesmo tempo pela última unidade | Exatamente uma 201 e uma 409; estoque final 0, nunca negativo |
| CA-11 | Corpo inválido: lista vazia, mais de 50 itens, `produto_id` repetido, quantidade 0, negativa, decimal ou texto, campo `preco`, total acima do limite | 422 com o campo e a mensagem; nada gravado |
| CA-12 | Sem token, ou como administrador | 401 e 403; nada gravado |
| CA-13 | Pedido fechado pela tela | Confirmação com número, itens e total; carrinho vazio; contador do cabeçalho em zero; botão não permite envio duplo |
| CA-14 | 409 na tela | Mostra, por item, o que faltou; atualiza estoque e quantidades do carrinho; o cliente ajusta e tenta de novo |
| CA-15 | Finalizar sem estar logado, e depois entrar | O login leva de volta ao carrinho, com os mesmos itens |

## Fora do escopo

- Pagamento: o pedido fica em `aguardando_pagamento`; mudar de status é da fase 5.
- Devolução de estoque ao cancelar, histórico ("Meus pedidos"), perfil e lista do administrador: fase 5.
- Carrinho no banco, vários aparelhos, cupons, frete e endereço de entrega.
- Chave de idempotência na API; a proteção contra envio duplo é só da tela (RN-14).

## Perguntas em aberto

Nenhuma. Decididas em 2026-12-02: só o perfil `cliente` compra (administrador recebe 403), o carrinho é mantido ao sair da conta, e a confirmação, ao ser recarregada, volta ao catálogo.
