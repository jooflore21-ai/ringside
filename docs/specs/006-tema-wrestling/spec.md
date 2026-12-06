# 006 — Tema wrestling: eventos, lutadores, facções e cinturões

> A fase 7 mudou duas regras daqui: não se coroa de novo quem já é campeão, e lutador ou cinturão desativado continua na luta em que já estava. Veja a [spec 007](../007-qualidade/spec.md).

**Requisitos:** conjunto equivalente da proposta própria (enunciado, seção "proposta própria"): CRUD completo de pelo menos 2 entidades com listagem, busca, filtro e paginação, relações 1:N e N:N. **Branch:** `feature/tema-wrestling` (a partir da `main`, depois da fase 5).
**Versão:** 1.2 (times nas lutas de duplas, cinturão em qualquer tipo de luta, campeão interino). **Status:** aprovada.

## Objetivo

Dar ao Ringside a cara de um promotor de luta livre. O visitante conhece o elenco, as facções, os cinturões e os eventos, vê quem luta contra quem e chega aos ingressos e à merch de cada um. O administrador cuida desse conteúdo.

As tabelas já existem (migrations 0001 e 0002 e o seed). Esta fase entrega as rotas, as regras e as telas sobre elas. Mudanças no banco: **0004** libera um produto a ter mais de um vínculo (RN-12), **0005** guarda o time de cada participante (RN-16) e **0006** permite o campeão interino (RN-19).

## Atores

| Ator | O que faz aqui |
| --- | --- |
| Visitante e cliente | Navegam pelas páginas públicas; do evento, do lutador, da facção ou do cinturão chegam aos produtos ligados |
| Administrador | Cria, edita e desativa eventos, lutadores, facções e cinturões; monta o card de lutas de cada evento; define o campeão de cada cinturão; liga um produto a um deles |

## Requisitos funcionais

| Código | Requisito | Critérios |
| --- | --- | --- |
| REQ-001 | A API deve listar, em páginas públicas, lutadores, facções, cinturões e eventos ativos, com paginação; lutadores aceitam busca pelo nome e filtros por alinhamento e facção; eventos aceitam filtro próximos/passados. | CA-01 a CA-04 |
| REQ-002 | A API deve mostrar o detalhe público de cada um: lutador (facção, títulos, lutas, produtos), facção (membros, títulos, produtos), cinturão (campeão atual e histórico de reinados) e evento (card de lutas e ingressos). Inativo ou inexistente responde 404. | CA-05 a CA-08 |
| REQ-003 | O administrador deve ter CRUD de lutadores, facções, cinturões e eventos, com validação na API e desativação no lugar de exclusão. | CA-09 a CA-12 |
| REQ-004 | O administrador deve montar o card de lutas de um evento (ordem, tipo, participantes, times nas duplas e cinturão em jogo), em uma operação só. | CA-13, CA-14, CA-22, CA-23 |
| REQ-005 | O administrador deve poder coroar um novo campeão ou vagar o título; o reinado anterior é encerrado e o histórico é preservado. | CA-15 a CA-17 |
| REQ-006 | O administrador deve poder ligar um produto a um evento (ingresso), lutador, facção ou cinturão (réplica), e as páginas públicas devem mostrar os produtos ligados. | CA-18 |
| REQ-007 | As rotas de escrita devem recusar acesso indevido e entradas inválidas. | CA-19 |
| REQ-008 | O site deve ter navegação para as quatro áreas e telas públicas e administrativas usáveis a partir de 360 px, com carregamento, erro e vazio. | CA-20, CA-21 |
| REQ-009 | O administrador deve poder coroar um campeão interino, unificar o título e encerrar um interinato, preservando o histórico. | CA-25 a CA-29 |

## Requisitos não funcionais

| Código | Requisito | Como medir |
| --- | --- | --- |
| NFR-001 | Telas usáveis em 360 px | Sem rolagem horizontal; alvos de toque de 44 px; cartões, não tabelas |
| NFR-002 | Acessibilidade básica | Imagens com `alt`, status com texto, `label` nos campos, teclado |
| NFR-003 | Rotas documentadas | Exemplos de sucesso e de erro em `/docs` |
| NFR-004 | Listas sem consulta por item | Detalhe e listas montados com poucas consultas (carregamento antecipado) |
| NFR-005 | Datas no horário de Brasília | Eventos exibidos em `America/Sao_Paulo` |

## Regras de negócio

| Regra | Descrição |
| --- | --- |
| RN-01 | Excluir é **desativar** (`ativo = false`), como em categorias e produtos: as chaves estrangeiras são `RESTRICT` e o histórico (reinados, lutas, pedidos) precisa continuar existindo. O administrador pode reativar. |
| RN-02 | O público só vê registros ativos. Um registro inativo responde 404 no detalhe e some das listas. Em listas e detalhes ligados (membros de uma facção, participantes de uma luta, campeão de um cinturão), um lutador ou facção inativos continuam com o nome no histórico, **sem link**. |
| RN-03 | Nomes únicos: `lutador.nome_ringue`, `faccao.nome`, `cinturao.nome` (409 ao repetir, ignorando maiúsculas). Evento não tem nome único. |
| RN-04 | Campos: lutador (`nome_ringue` 2–100, `alinhamento` face ou heel, `bio` até 2000, `foto_url`, `faccao_id` opcional); facção (`nome` 2–100, `descricao` até 2000, `logo_url`); cinturão (`nome` 2–100, `divisao` simples ou duplas, `descricao` até 2000, `imagem_url`); evento (`nome` 2–150, `data_hora` com fuso, `local` 2–150, `descricao` até 2000). Imagens são URL `http(s)`, como no produto. |
| RN-05 | Lutador só entra em facção ativa. Desativar uma facção não desfaz o vínculo dos membros. |
| RN-06 | **Card de lutas** (`PUT /eventos/{id}/lutas`): lista ordenada; a posição na lista é a `ordem` (1, 2, 3…). Cada luta tem `tipo` (simples, duplas ou triple_threat), `lutador_ids` e `cinturao_id` opcional. O corpo substitui o card inteiro, em uma transação: ou tudo, ou nada. Máximo de 15 lutas. |
| RN-07 | Participantes por tipo: simples exatamente 2, triple_threat exatamente 3, duplas exatamente 4. Sem lutador repetido na mesma luta; todos precisam estar ativos. |
| RN-08 | **Qualquer cinturão ativo pode estar em jogo em qualquer tipo de luta**: há título individual disputado em luta de duplas (em geral leva quem faz a contagem final) e título de duplas disputado em luta individual (a facção leva). O card só anuncia a disputa; quem vira campeão é definido na coroação (RN-09). |
| RN-09 | **Coroar** (`POST /cinturoes/{id}/campeao`): quem decide o formato é a divisão do cinturão, não o tipo da luta. Em cinturão `simples`, informa-se `lutador_id` (e não `faccao_id`); em `duplas`, informa-se `faccao_id` e a API grava como campeões **todos** os membros ativos da facção naquele momento (no mínimo 2). A regra vive no serviço, porque cruza tabelas. |
| RN-10 | Coroar encerra o reinado indiscutível em aberto (`fim` = início do novo) e abre outro, na mesma transação. O início é agora, ou a data informada, que não pode ser no futuro, nem anterior ao início do reinado atual, nem, com o título vago, anterior ao fim do último reinado. |
| RN-11 | **Vagar** (`POST /cinturoes/{id}/vagar`) encerra o reinado indiscutível. Se houver campeão interino, ele passa a indiscutível (RN-21); se não houver, o título fica vago. Sem campeão, 409. O histórico de reinados não se edita nem se apaga. |
| RN-12 | Um produto pode ligar-se a **mais de um** vínculo, no máximo **um de cada tipo** (um evento, um lutador, uma facção e um cinturão, em qualquer combinação), por exemplo a caneca do lutador X no show de Natal. Todos são opcionais. O vínculo aponta para registro existente (ativo ou não), senão 422 no campo. Isso exige a **migration 0004**, que remove a regra `ck_produto_um_vinculo` (as quatro colunas já existem). |
| RN-13 | Eventos: lista pública ordenada por data; `?quando=proximos` (padrão) do mais próximo ao mais distante, `?quando=passados` do mais recente ao mais antigo. |
| RN-14 | Listas e páginas públicas não exigem login e a resposta não depende de quem pede. A área administrativa exige administrador: 401 sem token, 403 para cliente. |
| RN-15 | Esta fase **não** registra resultados de luta (vencedor): o card é a programação do evento. |
| RN-16 | **Times:** em luta de `duplas`, os 4 participantes formam dois times de 2, informados no card, e a página mostra "A e B × C e D". Em `simples` e `triple_threat` não há time. (migration 0005; as lutas de duplas já gravadas recebem os times agrupando os lutadores por facção) |
| RN-17 | A **divisão** de um cinturão não muda depois que ele teve algum reinado (409): o formato do histórico depende dela. Estar em um card não trava a divisão. |
| RN-18 | Um cinturão tem no máximo **um campeão indiscutível** e **um campeão interino** ao mesmo tempo. |
| RN-19 | **Interino** (`POST /cinturoes/{id}/interino`): usado quando o campeão está machucado ou suspenso. O reinado do campeão continua em aberto e o do interino corre junto. Exige campeão indiscutível (senão 409); o interino segue a divisão (RN-09) e não pode incluir quem já é o campeão. Um novo interino encerra o anterior. O início não pode ser no futuro, nem anterior ao do campeão ou ao do interino anterior. |
| RN-20 | **Unificar** (`POST /cinturoes/{id}/unificar`, informando o vencedor: `campeao` ou `interino`): se o campeão vence, o interinato termina e o reinado dele segue sem interrupção; se o interino vence, o reinado do campeão termina e o do interino continua, agora como indiscutível, mantendo no histórico que começou como interino. Sem interino, 409. |
| RN-21 | Com um interino em aberto, **coroar** outro campeão responde 409: primeiro unifica-se ou encerra-se o interinato (`POST /cinturoes/{id}/interino/encerrar`). **Vagar** o título do campeão promove o interino a indiscutível. |

## Critérios de aceite

| Código | Dado / quando | Então |
| --- | --- | --- |
| CA-01 | `GET /lutadores` | Só ativos, paginados; `?busca=` ignora maiúsculas e acentos; `?alinhamento=` e `?faccao=` filtram e combinam |
| CA-02 | `GET /faccoes` e `GET /cinturoes` | Só ativos, paginados; o cinturão traz o campeão atual e o interino, se houver |
| CA-03 | `GET /eventos` | Só ativos; `quando=proximos` e `quando=passados` separam por data, na ordem da RN-13 |
| CA-04 | Parâmetro inválido (tamanho 0, alinhamento desconhecido, `quando` desconhecido) | 422 com o campo |
| CA-05 | `GET /lutadores/{id}` | Dados do lutador, facção, títulos que detém ou deteve, lutas de que participou e produtos ligados |
| CA-06 | `GET /faccoes/{id}` | Dados, membros (ativos com link, inativos só com nome), títulos de duplas e produtos |
| CA-07 | `GET /cinturoes/{id}` | Dados, campeão atual e histórico completo de reinados, do mais recente ao mais antigo |
| CA-08 | `GET /eventos/{id}` | Dados, card de lutas na ordem, com participantes e cinturão em jogo, e ingressos ativos; registro inativo ou inexistente: 404 |
| CA-09 | `POST` de lutador, facção, cinturão ou evento válidos | 201 com o registro; nome repetido: 409; campo inválido: 422 |
| CA-10 | `PUT` de cada um | 200 com o registro atualizado; inexistente: 404 |
| CA-11 | `DELETE` de cada um | 204; o registro passa a inativo, some do público e continua no histórico; `PUT` com `ativo: true` o reativa |
| CA-12 | Lutador em facção inexistente ou inativa | 422 no campo `faccao_id` |
| CA-13 | `PUT /eventos/{id}/lutas` válido | 200 com o card novo, na ordem enviada; o card antigo é substituído por inteiro |
| CA-14 | Card com participantes demais ou de menos, lutador repetido, lutador inativo ou mais de 15 lutas | 422 apontando a luta e o campo; o card antigo continua intacto |
| CA-15 | Coroar em cinturão de simples com um lutador | O reinado atual termina e outro começa; o histórico mostra os dois |
| CA-16 | Coroar em cinturão de duplas com uma facção | Todos os membros ativos da facção naquele momento viram os campeões (3 membros, 3 campeões); com menos de 2: 422 |
| CA-17 | Coroar com dado da divisão errada (facção em simples, lutador em duplas) ou início inválido (RN-10); vagar sem campeão | 422 (os dois primeiros) e 409 (o último); nada muda |
| CA-18 | Produto com um ou mais vínculos (ex.: lutador e evento) | Aparece no detalhe de cada um dos ligados; vínculo para registro inexistente: 422 no campo; produto sem vínculo continua válido |
| CA-19 | Escrita sem token ou como cliente | 401 e 403; nada gravado |
| CA-20 | Navegação | Menu com Eventos, Lutadores, Facções e Cinturões, usável em 360 px e no teclado |
| CA-21 | Telas públicas e administrativas | Listas em cartões, detalhe, formulários e o editor do card funcionam em 360 px, com carregamento, erro e vazio |
| CA-22 | Luta de duplas com dois times de 2 | O card grava e mostra os times; times faltando, desiguais ou com lutador repetido: 422; time em luta simples ou triple threat: 422 |
| CA-23 | Cinturão de simples em luta de duplas, ou de duplas em luta simples | O card é aceito |
| CA-24 | Mudar a divisão de um cinturão | Sem reinados: 200; com reinado: 409 |
| CA-25 | Coroar interino com campeão em aberto | Os dois reinados ficam em aberto e aparecem identificados nas páginas |
| CA-26 | Interino sem campeão; interino que inclui o campeão; segundo interino | 409; 422; o interino anterior é encerrado |
| CA-27 | Unificar com vitória do campeão | O interinato termina; o reinado do campeão não muda |
| CA-28 | Unificar com vitória do interino | O reinado do campeão termina; o do interino continua como indiscutível, com a data da unificação |
| CA-29 | Coroar com interino em aberto; vagar com interino; encerrar o interinato | 409; o interino vira indiscutível; o campeão continua e o interino termina |

## Fora do escopo

- Resultados de luta, ranking, pontuação e histórico de vitórias (RN-15).
- Venda de ingresso por assento ou por setor além dos produtos já existentes.
- Upload de imagens: continua sendo link.
- Editar ou apagar reinados antigos; correção de histórico é feita por nova coroação.
- Cadastro de lutas soltas fora de um evento.

## Perguntas em aberto

As cinco da versão 1.0 foram decididas (uma fase só; sem resultados; card substituído por inteiro; retrato da facção na coroação; produto com mais de um vínculo). Para a 1.2, recomendações a confirmar:

1. **Vagar o título com um interino em aberto promove o interino** a campeão indiscutível (RN-21). Alternativa: o cinturão fica totalmente vago.
2. **Coroar um terceiro com interino em aberto é bloqueado** (RN-21): primeiro unifica-se ou encerra-se o interinato. Assim não sobra um interino sem o campeão que ele substitui.
3. **Sem limite de 4 campeões em duplas** (RN-09): todos os membros ativos da facção são campeões; o mínimo continua 2.
