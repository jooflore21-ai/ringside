# Auditoria de acessibilidade: Ringside

**Padrão:** WCAG 2.1 AA. **Data:** 05/12/2026. **Base:** branch atual, dados do seed.

## Como foi feita

- **Navegador interno:** 15 rotas públicas em 360 px, com medição por script (contraste do texto, nome dos controles, `alt`, títulos, alvos, rolagem); 12 delas também em 320 px.
- **Teclado:** Tab e Enter no cadastro, no catálogo e no detalhe do produto.
- **Leitura de código:** telas do administrador, pedidos e perfil, que exigem login.
- **Não verificado:** telas logadas no navegador, leitor de tela de verdade (NVDA ou TalkBack), devolução de foco dos diálogos, zoom de texto isolado e celular físico.

## Resumo

**Problemas:** 15. **Críticos:** 0. **Importantes:** 6. **Menores:** 9.

Nada impede a compra pelo teclado. Os problemas importantes estão em contraste, foco e troca de página.

## O que já está certo

- Sem controle sem nome, imagem sem `alt` ou alvo menor que 44 px na área principal das 15 rotas.
- Um único `h1` em cada uma; `lang="pt-BR"`; `header`, `nav`, `main` e busca marcados.
- Sem rolagem horizontal em 320 px (critério 1.4.10).
- Login com erro: o foco vai ao campo, com `aria-invalid` e a mensagem ligada por `aria-describedby`.
- Contagem de resultados anunciada nas listas; estados de pedido e de cadastro escritos, não só coloridos.
- Texto secundário (9,44:1), texto de erro (5,09:1) e botão vermelho preenchido (4,98:1) passam.

## Achados

### Perceptível

| # | Problema | Critério | Gravidade | Correção |
| --- | --- | --- | --- | --- |
| P1 | Vermelho `#D32F2F` usado como texto: aba selecionada em Eventos, botão contornado ("Limpar filtros") e rótulo do campo em foco. Pelo tema, vale também para os botões contornados do administrador | 1.4.3 | 🟡 Importante | Texto em `#FF8A80` (8,21:1); o vermelho escuro fica só em preenchimento |
| P2 | Borda dos campos sem foco quase some no fundo (2,06:1) | 1.4.11 | 🟡 Importante | Borda com pelo menos 3:1 |
| P3 | Campo em foco fica vermelho, quase igual ao campo com erro (1,35:1 entre os dois) | 1.4.1 | 🟢 Menor | Foco em dourado; vermelho só para erro |
| P4 | Títulos pulam de `h2` para `h6`: "Luta N" no evento (visto); cartões de produto e categoria no administrador (código) | 1.3.1 | 🟢 Menor | Usar `component="h2"` ou `"h3"` |
| P5 | Imagem de cartão repete o nome que o link já diz; no administrador, "Imagem de X" ao lado de "X" (código) | 1.1.1 | 🟢 Menor | `alt=""` nas miniaturas; manter nas fotos do detalhe |

### Operável

| # | Problema | Critério | Gravidade | Correção |
| --- | --- | --- | --- | --- |
| O1 | O título da aba é sempre "Ringside — ingressos e merch" | 2.4.2 | 🟡 Importante | Um título por tela ("Eventos — Ringside") |
| O2 | Ao trocar de página, o foco cai no `body` e nada avisa o leitor de tela | 2.4.3 | 🟡 Importante | Levar o foco ao conteúdo quando o caminho mudar |
| O3 | Foco pouco visível: nos cartões só um véu (1,46:1); nos botões só o efeito de onda | 2.4.7 | 🟡 Importante | Contorno dourado de 2 px em tudo que recebe foco (11,49:1) |
| O4 | O foco se perde quando o botão some ou desliga: quantidade no limite e remover item do carrinho (vistos); paginação na ponta e mover ou remover luta (código) | 2.4.3 | 🟡 Importante | Manter o botão focável (`aria-disabled`) ou levar o foco ao próximo controle |
| O5 | Não há "pular para o conteúdo". Os marcos da página já atendem o mínimo | 2.4.1 | 🟢 Menor | Link visível ao receber foco |

### Compreensível

| # | Problema | Critério | Gravidade | Correção |
| --- | --- | --- | --- | --- |
| U1 | No editor do card, os campos de lutador ficam vermelhos, mas a mensagem não está ligada a eles (código) | 3.3.1 | 🟢 Menor | `aria-describedby` apontando para a mensagem |
| U2 | O carrinho é anunciado como "Carrinho com 1 itens" | 4.1.2 | 🟢 Menor | Singular e plural |

### Robusto

| # | Problema | Critério | Gravidade | Correção |
| --- | --- | --- | --- | --- |
| R1 | O menu do celular abre sem papel de diálogo nem nome, e a página atual não é marcada | 4.1.2 | 🟢 Menor | `role="dialog"`, nome e `aria-current` |
| R2 | Remover item não é anunciado; o seletor de quantidade anuncia só o número | 4.1.3 | 🟢 Menor | Aviso com o nome do produto e a nova quantidade |
| R3 | As abas "Próximos" e "Passados" não apontam para um painel | 4.1.2 | 🟢 Menor | `aria-controls` e `role="tabpanel"` |

## Contraste

| Elemento | Texto ou borda | Fundo | Razão | Mínimo | Passa? |
| --- | --- | --- | --- | --- | --- |
| Aba selecionada, botão contornado | `#D32F2F` | `#121212` | 3,76:1 | 4,5:1 | ❌ |
| O mesmo vermelho sobre cartão | `#D32F2F` | `#1E1E1E` | 3,35:1 | 4,5:1 | ❌ |
| Borda de campo sem foco | `#494949` | `#121212` | 2,06:1 | 3:1 | ❌ |
| Destaque de foco do cartão | véu branco 12% | cartão | 1,46:1 | 3:1 | ❌ |
| Links e botões de texto | `#FF8A80` | `#121212` | 8,21:1 | 4,5:1 | ✅ |
| Texto secundário | `#B8B8B8` | `#121212` | 9,44:1 | 4,5:1 | ✅ |
| Mensagem de erro | `#F44336` | `#121212` | 5,09:1 | 4,5:1 | ✅ |
| Botão preenchido | `#FFFFFF` | `#D32F2F` | 4,98:1 | 4,5:1 | ✅ |
| Dourado proposto para o foco | `#FFC107` | `#121212` | 11,49:1 | 3:1 | ✅ |

## Teclado

| Elemento | Tab | Enter ou Espaço | Esc | Observação |
| --- | --- | --- | --- | --- |
| Logo e links | Alcança | Navega | — | Contorno padrão do navegador, visível |
| Botões do topo | Alcança | Aciona | — | Foco fraco (O3) |
| Campos do cadastro | Em ordem | — | — | Foco com cara de erro (P3) |
| Cartão de produto | Alcança | Abre | — | Véu quase invisível (O3); depois o foco se perde (O2) |
| Seletor de quantidade | Alcança | Muda | — | No limite o foco vai para o `body` (O4) |
| Menu do celular | Percorre | Escolhe | Fecha e devolve o foco | Conferido na fase 6 |

## Leitor de tela (pelos atributos; sem leitor de verdade)

| Elemento | O que é exposto | Problema |
| --- | --- | --- |
| Ícone do carrinho | "Carrinho com 1 itens" | Concordância (U2) |
| Troca de página | Nada | Sem aviso (O1, O2) |
| Menu do celular | Lista "Áreas do site" | Sem diálogo e sem página atual (R1) |
| Quantidade | "1" | Sem contexto (R2) |
| Busca no catálogo | "N produtos" a cada busca | Nenhum |

## Prioridade

1. **Troca de página (O1, O2):** quem usa leitor de tela não percebe que a tela mudou.
2. **Foco (O3, O4, P3):** quem usa só teclado perde o lugar, sobretudo no carrinho.
3. **Contraste (P1, P2):** afeta baixa visão e uso do celular sob sol; é ajuste de tema, em um arquivo.
4. **Menores (P4, P5, O5, U1, U2, R1 a R3):** baratos, entram junto.

## Antes de considerar fechado

- Repetir a medição nas telas logadas, com o login feito pelo autor.
- Uma passada com NVDA no Windows ou TalkBack no celular: compra completa.
