# 007 — Desenho técnico

Como a [spec](spec.md) será cumprida. Sem rotas novas.

## Verificações

| Tema | Como |
| --- | --- |
| Subida do zero | Clone em pasta temporária e `docker compose -p ringside_limpo up --build`, com as portas livres (o projeto de desenvolvimento é parado antes, sem `down -v`). O volume de teste é removido ao final |
| Segredos | Busca no código e em `git log -p` por chaves, senhas e URLs de banco |
| 360 px e desktop | Roteiro por rota no navegador interno, medindo largura de rolagem e altura dos alvos |
| Teclado | Roteiro manual com Tab, Enter e Esc |
| Acessibilidade | Script próprio de medição (contraste, nomes, `alt`, títulos, alvos), rodado no console do navegador; sem dependência nova |
| Estados | API desligada e banco sem dados no projeto limpo; rede lenta pelo navegador |
| Swagger | `tests/test_openapi.py` percorre o `openapi.json` e falha se faltar resumo, exemplo ou erro |
| Índice | `EXPLAIN` da busca com `enable_seqscan` desligado, porque a tabela do seed é pequena |

## Contraste e foco (tema)

Tudo em `tema.js`, sem mexer tela por tela.

| Item | Mudança | CA |
| --- | --- | --- |
| Vermelho como texto | Botão contornado, aba selecionada e demais textos em `primary` usam `#FF8A80`; `#D32F2F` fica em preenchimento | CA-09 |
| Borda dos campos | `rgba(255,255,255,0.4)` (cerca de 3,6:1) | CA-17 |
| Foco dos campos | Borda e rótulo em dourado `#FFC107`; erro continua vermelho | CA-18 |
| Foco geral | Contorno de 2 px dourado em `.Mui-focusVisible` e em `:focus-visible` | CA-17, CA-18 |

## Navegação, foco e avisos

| Item | Mudança | CA |
| --- | --- | --- |
| Pular para o conteúdo | Link no `Layout.jsx`, visível ao receber foco, apontando para o `main` | CA-08 |
| Título por página | O `Layout` copia o `h1` da tela para o título da aba ("Eventos — Ringside"), em um hook só | CA-08 |
| Troca de página | O `Layout` leva o foco ao `main` quando o caminho muda; mudança só de filtro ou página da lista não mexe no foco; formulário com foco próprio tem prioridade | CA-19 |
| Botão no limite | Quantidade e paginação usam `aria-disabled` e ignoram o clique, sem sair da ordem do teclado | CA-20 |
| Remover | No carrinho, o foco vai ao próximo item (ou ao título) e uma região `status` anuncia o que saiu; no card, o foco vai ao botão "Adicionar luta" | CA-20 |
| Menu do celular | Gaveta com `role="dialog"` e nome; `aria-current` nos itens | CA-21 |
| Abas de eventos | `id`, `aria-controls` e `role="tabpanel"` | CA-21 |
| Títulos e imagens | `component` correto onde hoje sai `h6`; `alt=""` nas miniaturas | CA-21 |
| Textos | Erro do card ligado por `aria-describedby`; "1 item" no singular | CA-21 |

## Correções da revisão de código

Sem rotas novas. As quatro primeiras seguem a recomendação de "Para confirmar" e mudam se a resposta for outra.

| Item | Mudança | CA |
| --- | --- | --- |
| Cancelamento pendente | `mudar_status` recusa com 409 qualquer destino diferente de `cancelado` quando há solicitação; `permitidos` passa a refletir isso | CA-24 |
| Recoroar | `coroar` e `coroar_interino` comparam facção e lutadores com o reinado em aberto do mesmo tipo e respondem 422 | CA-25 |
| Desativado no card | `substituir_card` aceita o inativo que já estava na luta, comparando com o card gravado antes de apagá-lo | CA-26 |
| Estoque | `ProdutoEntrada` ganha `estoque_lido` opcional; `atualizar` trava a linha e responde 409 se o estoque for outro. Edição e "Reativar" enviam o campo | CA-27 |
| Card não salvo | O formulário do evento fica sabendo que o card mudou e pede confirmação antes de sair | CA-23 |
| Página além do fim | `Paginacao` fora do estado vazio e retorno à última página quando `total > 0` e a lista vem vazia | CA-28 |
| Mensagens | Traduções de `literal_error`, data e fuso em `erros.py`; exemplos dos cinturões atualizados; teste que recusa "Input should" | CA-29 |
| Datas antigas | `deCampoDataHora` calcula o deslocamento de `America/Sao_Paulo` na data informada | CA-30 |
| Botão do administrador | `pode_solicitar_cancelamento` é falso para quem não é o cliente dono | CA-30 |
| Spec 005 | Linha do REQ-010 consertada | CA-31 |

Os documentos das fases 5 e 6 ganham uma nota apontando para a regra que mudou aqui.

## Outras correções

| Item | Mudança |
| --- | --- |
| Índice da busca | `0007_indice_busca` com a extensão `pg_trgm` e índice GIN sobre o nome sem acento e em minúsculas, a mesma expressão da consulta |
| Ajustes visuais 1 a 4 | Tema (autofill), espaçamento do diálogo, posição do aviso e foco do diálogo de categoria |

O que as verificações encontrarem entra em `tarefas.md` antes de ser corrigido; mudança de comportamento volta para a spec.

## Documentos

- **DER e modelo lógico:** `docs/modelo-logico.md`, escrito a partir dos modelos SQLAlchemy, com o diagrama em Mermaid. Substituir `der.png`, `.docx` e `.pdf` depende da revisão do autor.
- **README:** acrescenta telas e rotas, decisões para a arguição (`NUMERIC`, preço no item, transação do pedido, carrinho, token no navegador) e o roteiro de demonstração.

## Decisões

| Decisão | Motivo |
| --- | --- |
| Projeto Compose separado para o teste limpo | Não apaga os dados de desenvolvimento |
| Sem ferramenta nova no front | A auditoria é pontual; o que precisa ficar automatizado está no pytest |
| Dourado como cor de foco | Já é a segunda cor do tema, tem 11,49:1 no fundo e não se confunde com erro |
| Correções de contraste no tema | Um lugar só, valendo para as telas atuais e futuras |
| Teste em celular real fica com o autor | Depende do aparelho e da rede dele |
