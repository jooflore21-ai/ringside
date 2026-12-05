# 006 — Desenho técnico

Como a [spec](spec.md) será cumprida. `evento`, `lutador`, `faccao`, `cinturao`, `luta`, `participante`, `reinado`, `reinado_lutador` e as quatro colunas de vínculo de `produto` já existem (migrations 0001 e 0002) e o seed já os preenche. As migrations 0005 e 0006 estão na seção da versão 1.2. **`0004_produto_varios_vinculos`:** remove a regra `ck_produto_um_vinculo` para um produto poder ter um evento, um lutador, uma facção e um cinturão ao mesmo tempo (RN-12). O `downgrade` recria a regra, e só funciona se nenhum produto tiver mais de um vínculo.

## Contrato da API

Mesmo padrão das fases 2 e 3: leituras públicas no recurso, escrita e listagem com inativos para o administrador.

| Método e rota | Acesso | Sucesso | Erros | Requisito |
| --- | --- | --- | --- | --- |
| `GET /lutadores`, `/faccoes`, `/cinturoes`, `/eventos` | Público | 200 página de resumos | 422 | REQ-001 |
| `GET /lutadores/{id}`, `/faccoes/{id}`, `/cinturoes/{id}`, `/eventos/{id}` | Público | 200 detalhe | 404, 422 | REQ-002 |
| `GET /admin/lutadores`, `/admin/faccoes`, `/admin/cinturoes`, `/admin/eventos` | Admin | 200 página com inativos | 401, 403, 422 | REQ-003 |
| `POST` nas quatro coleções | Admin | 201 | 401, 403, 409, 422 | REQ-003 |
| `PUT /{recurso}/{id}` | Admin | 200 | 401, 403, 404, 409, 422 | REQ-003 |
| `DELETE /{recurso}/{id}` | Admin | 204 (desativa) | 401, 403, 404 | REQ-003 |
| `PUT /eventos/{id}/lutas` | Admin | 200 `EventoDetalhe` | 401, 403, 404, 422 | REQ-004 |
| `POST /cinturoes/{id}/campeao` | Admin | 200 `CinturaoDetalhe` | 401, 403, 404, 409 (interino em aberto), 422 | REQ-005 |
| `POST /cinturoes/{id}/vagar` | Admin | 200 `CinturaoDetalhe` | 401, 403, 404, 409 | REQ-005 |
| `POST`/`PUT /produtos` (existente) | Admin | com `evento_id`, `lutador_id`, `faccao_id`, `cinturao_id` opcionais e combináveis; a API confere que cada id existe | 422 | REQ-006 |

As rotas fixas (`/campeao`, `/vagar`, `/lutas`) vêm depois das de `{id}` sem conflito, porque o método ou o sufixo as distingue.

### Entrada e saída (resumo)

- **Resumos (lista):** lutador `{id, nome_ringue, alinhamento, foto_url, faccao: {id, nome}|null, ativo}`; facção `{id, nome, logo_url, membros: n, ativo}`; cinturão `{id, nome, divisao, imagem_url, campeao_atual: {...}|null, ativo}`; evento `{id, nome, data_hora, local, ativo}`. `ativo` só vem na lista do admin.
- **`LutadorDetalhe`:** resumo + `bio`, `titulos: [{cinturao, inicio, fim|null}]`, `lutas: [{evento, ordem, tipo, cinturao|null}]`, `produtos: [ProdutoPublico]`.
- **`FaccaoDetalhe`:** resumo + `descricao`, `membros: [{id, nome_ringue, ativo}]`, `titulos`, `produtos`.
- **`CinturaoDetalhe`:** resumo + `descricao`, `reinados: [{id, inicio, fim|null, campeoes: [{id, nome_ringue, ativo}], faccao: {id, nome}|null}]` do mais novo ao mais antigo, `produtos`.
- **`EventoDetalhe`:** resumo + `descricao`, `lutas: [{ordem, tipo, cinturao|null, participantes: [{id, nome_ringue, ativo, time|null}]}]`, `ingressos: [ProdutoPublico]`.
- **Entradas:** `LutadorEntrada`, `FaccaoEntrada`, `CinturaoEntrada`, `EventoEntrada` com `extra="forbid"` e os limites da RN-04; as de edição aceitam `ativo`.
- **`CardEntrada`:** `{lutas: [{tipo, lutador_ids?, times?, cinturao_id?}]}`, de 0 a 15 lutas (lista vazia limpa o card). Duplas usa `times` (duas listas de 2); os outros tipos usam `lutador_ids`.
- **`CoroacaoEntrada`:** `{lutador_id?, faccao_id?, inicio?}`; a combinação válida depende da divisão do cinturão (RN-09), conferida no serviço.
- **422 do serviço** usa `DadoInvalido(campo, mensagem)`, com o caminho do campo (`lutas.2.lutador_ids`) para a tela mostrar no lugar certo.

Acrescentado na implementação:

- `GET /admin/{recurso}/{id}` para as quatro entidades: o formulário precisa ler registros inativos.
- `ativo` vem em todas as saídas, não só na lista do administrador.
- A divisão travada e o início com o título vago passaram para a spec (RN-17 e RN-10).
- No front, um `CartaoTema` e um formulário e uma lista administrativos configuráveis (`temaConfig.js`) substituem componentes repetidos por entidade.

## Versão 1.2: times e campeão interino

**Migration `0005_times_na_luta`:** coluna `participante.time` (`SMALLINT NULL`, `CHECK time IN (1, 2)`). Preenche as lutas de duplas existentes ordenando por facção e id: os dois primeiros no time 1, os outros no time 2.

**Migration `0006_campeao_interino`:** `reinado.interino` (`BOOLEAN NOT NULL DEFAULT false`, começou como interino) e `reinado.unificado_em` (`TIMESTAMPTZ NULL`, quando passou a indiscutível). O índice `uq_reinado_atual_por_cinturao` é trocado por dois índices únicos parciais, um para o indiscutível em aberto (`fim IS NULL AND (NOT interino OR unificado_em IS NOT NULL)`) e outro para o interino em aberto (`fim IS NULL AND interino AND unificado_em IS NULL`). O `downgrade` só funciona sem dois reinados em aberto no mesmo cinturão.

| Método e rota | Sucesso | Erros |
| --- | --- | --- |
| `POST /cinturoes/{id}/interino` (`CoroacaoEntrada`) | 200 `CinturaoDetalhe` | 401, 403, 404, 409 (sem campeão), 422 |
| `POST /cinturoes/{id}/unificar` (`{vencedor: "campeao" \| "interino"}`) | 200 | 401, 403, 404, 409 (sem interino), 422 |
| `POST /cinturoes/{id}/interino/encerrar` | 200 | 401, 403, 404, 409 (sem interino) |

- **Card:** em luta de duplas, a entrada traz `times: [[a, b], [c, d]]`, sem `lutador_ids`; a saída traz `time` em cada participante. Não há validação de divisão × tipo.
- **Saídas:** `CinturaoResumo` ganha `campeao_interino`; cada reinado ganha `interino` e `unificado_em`.
- **Transações:** interino, unificar, encerrar e vagar travam o cinturão, como a coroação.
- **Telas:** o editor do card separa "Time A" e "Time B" nas duplas; o painel do campeão ganha coroar interino, unificar (escolhendo o vencedor) e encerrar interinato; páginas e histórico marcam "Interino".

## Camadas

| Camada | Arquivos |
| --- | --- |
| Rotas | `rotas_lutadores.py`, `rotas_faccoes.py`, `rotas_cinturoes.py`, `rotas_eventos.py`; listagens do admin entram em `rotas_admin.py` |
| Serviços | `servicos/lutadores.py`, `faccoes.py`, `cinturoes.py` (coroar, vagar), `eventos.py` (card) |
| Repositórios | um por entidade, com carregamento antecipado (`selectinload`/`joinedload`) |
| Schemas | `schemas/lutador.py`, `faccao.py`, `cinturao.py`, `evento.py`; `schemas/produto.py` ganha os vínculos |
| Testes | `test_lutadores.py`, `test_faccoes.py`, `test_cinturoes.py`, `test_eventos.py`, `test_produtos.py` (vínculos) |

Reaproveita `Pagina`, `Pagina_`, `Tamanho`, `IdNaUrl`, `texto`, a validação de URL do produto, `normalizar` (busca sem acento) e `exemplo_problema`.

## Fluxos de serviço

**Card (`eventos.substituir_card`)**
1. Trava o evento (`FOR UPDATE`); 404 se não existe.
2. Valida cada luta (tipo × participantes ou times, repetidos) e confere em uma consulta só que todos os lutadores e cinturões existem e estão ativos. Qualquer problema: `DadoInvalido` com o caminho do campo, antes de mexer em dados.
3. Apaga as lutas atuais (o `cascade` leva os participantes) e cria as novas com `ordem = posição + 1`. Para não bater na `UNIQUE (evento_id, ordem)`, o `DELETE` é emitido (`flush`) antes dos `INSERT`.
4. Um `commit`; erro: `rollback` e o card antigo fica como estava.

**Coroar (`cinturoes.coroar`)**
1. Trava o cinturão; 404 se não existe ou está inativo; 409 se há interino em aberto.
2. Confere a combinação: `simples` exige `lutador_id` ativo e proíbe `faccao_id`; `duplas` exige `faccao_id` ativa e proíbe `lutador_id`, e lê os membros ativos da facção (pelo menos 2; todos viram campeões).
3. Valida o início (padrão agora; não anterior ao início do reinado atual; não no futuro).
4. Fecha o reinado em aberto (`fim = inicio`), abre o novo com `ReinadoLutador` dos campeões, `commit`.

**Vagar:** trava o cinturão, exige campeão indiscutível (409 se não houver), define `fim = now()`; havendo interino, ele recebe `unificado_em = now()`. `commit`.

## Telas (começando em 360 px)

| Rota | Tela | Notas |
| --- | --- | --- |
| `/eventos`, `/eventos/:id` | Lista (próximos/passados) e card de lutas com ingressos | `?quando=`; data em Brasília |
| `/lutadores`, `/lutadores/:id` | Lista com busca, filtros e paginação; ficha com facção, títulos, lutas e merch | Filtros na URL, como o catálogo |
| `/faccoes`, `/faccoes/:id` | Lista e página com membros, títulos e merch | |
| `/cinturoes`, `/cinturoes/:id` | Lista com campeão atual; página com histórico | |
| `/admin/eventos`, `/admin/eventos/novo`, `/admin/eventos/:id` | Lista, formulário e **editor do card** (adicionar luta, escolher tipo, participantes e cinturão, reordenar com botões subir/descer, remover) | Sem arrastar: botões de 44 px |
| `/admin/lutadores`, `/admin/faccoes`, `/admin/cinturoes` (+ `/novo`, `/:id`) | Lista com desativar/reativar e formulário | `DialogoConfirmacao` ao desativar |
| `/admin/cinturoes/:id` | Formulário + painel do campeão: coroar (campeão ou interino), unificar, encerrar interinato e vagar | Coroar escolhe lutador (simples) ou facção (duplas) |
| `/admin/produtos/:id` | Formulário existente ganha quatro seletores opcionais (evento, lutador, facção, cinturão), combináveis | |

**Navegação (CA-20):** no celular, o cabeçalho ganha um botão de menu (`Drawer`) com Eventos, Lutadores, Facções e Cinturões; a partir de `md`, os links ficam na barra. O botão e os itens têm 44 px e nome acessível.

Reaproveita `CardProduto`, `ImagemProduto`, `SeloStatus`, `EstadoRequisicao`, `Paginacao`, `FiltrosCatalogo` (como modelo para a busca com espera de digitação), `useCarregar`, `useFormulario`, `DialogoConfirmacao`, `CabecalhoAdmin` e `formatarPreco`. Novos: `CartaoLutador`, `CartaoFaccao`, `CartaoCinturao`, `CartaoEvento`, `LutaDoCard`, `EditorCard`, `PainelCampeao`.

## Decisões

| Decisão | Motivo |
| --- | --- |
| `PUT` substitui o card inteiro | Ordem sem buracos, uma validação e uma transação; evita CRUD de lutas soltas |
| Coroar fecha e abre o reinado na mesma transação | Os índices únicos parciais garantem um só indiscutível e um só interino; sem janela com dois ou zero |
| Campeões de duplas gravados em `reinado_lutador` no ato | Retrato do momento; o título continua no histórico do lutador se ele sair da facção |
| Regra simples × duplas no serviço | O banco não cruza `cinturao.divisao` com `reinado.faccao_id` (decisão do plano) |
| Inativo mantém o nome no histórico, sem link | O histórico não some e a página pública nunca leva a um 404 |
| Interino é um reinado com marca, não outra tabela | Histórico, campeões e travas continuam iguais |
| Reordenar por botões, não por arrastar | Acessível por teclado e confiável no toque |
