# Design: Ringside

Mundo visual: noite de ginásio. Fundo quase preto, vermelho da promoção como cor de ação, dourado como destaque de decisão e de seleção.

## Cor
| Papel | Valor | Uso |
| --- | --- | --- |
| Fundo | `#121212` | página |
| Papel | `#1e1e1e` e `#262626` | superfícies |
| Principal (`--cor`) | `#d32f2f`, configurável | botões, data, marca |
| Texto da marca | `#ff8a80` | links e título da marca sobre fundo escuro |
| Ouro | `#ffc107` | seleção, ação principal de reserva, prêmio |
| Texto | `#f5f5f5` e `#b8b8b8` | principal e secundário |
| Sucesso | `#66bb6a` | pago, entrou |

## Tipografia
- Títulos, marca, números grandes e nome nas cartas: **Barlow Condensed** (700 e 800), caixa alta, tracking +0,02em.
- Corpo e controles: **Barlow** 400 a 700, 16 px e linha 1,45.
- Escala: h1 2,3 / 2,8 / 3,6 rem (celular, tablet, computador); h2 1,5 rem (1,75 no computador).
- Fonte vinda do Google Fonts no protótipo; no produto real, hospedar junto com o site.

## Forma e movimento
- Raio 12 px nas superfícies, 10 px nos botões. Sem sombra dura, sem brilho sem deslocamento.
- Avisos usam borda completa e um ponto de cor, nunca barra lateral.
- Movimento curto (150 a 350 ms) com saída exponencial; `prefers-reduced-motion` desliga.

## Navegação
- Celular: barra inferior com até 5 itens. Computador: menu no topo.
- Conteúdo até 1100 px (1240 px em telas largas).

## Superfícies do navegador
Seleção dourada, cursor dourado, rolagem escura, `accent-color` na cor da marca, números tabulares.
