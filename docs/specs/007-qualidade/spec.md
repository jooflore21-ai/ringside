# 007 — Qualidade e entrega

**Requisitos:** requisitos não funcionais (enunciado, seção 4), modelagem entregue (seção 5) e o que a seção 6 cobra de organização e interface. **Branch:** `feature/qualidade` (depois das fases 5 e 6 na `main`).
**Versão:** 1.3. **Status:** aprovada em 05/12/2026.

**Mudanças:**

- **1.1:** confirmadas as três primeiras decisões; entraram os achados da [auditoria de acessibilidade](auditoria-acessibilidade.md) (CA-17 a CA-22) e o índice da busca (REQ-009, CA-16).
- **1.2:** entraram os defeitos achados na revisão de código das fases 5 e 6 (REQ-010, CA-23 a CA-31), com quatro regras para confirmar.
- **1.3:** aprovada, com as quatro regras como recomendadas. A entrega foi antecipada para 05/12/2026: o CI saiu da fase 8 para cá (REQ-011, CA-32), e o que não couber no prazo fica registrado como pendente em `tarefas.md`.

## Objetivo

Nenhuma funcionalidade nova. Esta fase confere o sistema inteiro contra os requisitos não funcionais, corrige o que falhar e deixa a entrega pronta para a banca.

## Requisitos

| Código | Requisito | Critérios |
| --- | --- | --- |
| REQ-001 | O sistema deve subir do zero com `docker compose up`, seguindo só o README, com migrations e seed. | CA-01, CA-02 |
| REQ-002 | Nenhum segredo no código ou no histórico do Git; CORS restrito à origem do front. | CA-03, CA-04 |
| REQ-003 | Toda tela deve ser usável em 360 px e no desktop, inclusive em um celular de verdade. | CA-05, CA-06 |
| REQ-004 | Acessibilidade: uso por teclado, `label` nos campos, `alt` nas imagens, HTML semântico, contraste, foco visível e avisos para leitor de tela. | CA-07 a CA-09, CA-17 a CA-22 |
| REQ-005 | Toda tela que consome a API deve tratar carregamento, erro e lista vazia. | CA-10 |
| REQ-006 | O Swagger deve ter resumo, exemplo e erros documentados nas rotas. | CA-11 |
| REQ-007 | O DER, o modelo lógico, o README e as specs devem descrever o banco e o sistema como estão hoje. | CA-12, CA-13, CA-31 |
| REQ-008 | O que ficou sem verificar nas fases anteriores e os ajustes visuais anotados devem ser resolvidos. | CA-14, CA-15 |
| REQ-009 | A busca de produto por parte do nome deve poder usar índice. | CA-16 |
| REQ-010 | Os defeitos achados na revisão de código devem ser corrigidos, cada um com teste na API ou conferência na tela. | CA-23 a CA-30 |
| REQ-011 | Os testes da API devem rodar sozinhos no GitHub Actions a cada push e Pull Request. | CA-32 |

## Critérios de aceite

| Código | Cenário | Esperado |
| --- | --- | --- |
| CA-01 | Clone limpo, `.env` copiado do exemplo, projeto Compose separado (não apaga o banco de desenvolvimento) | Os três serviços sobem; `/saude`, `/docs` e o front respondem |
| CA-02 | Banco recém-criado | O seed deixa pelo menos 1 administrador, 3 categorias e 15 produtos; subir de novo não duplica |
| CA-03 | Busca por senhas, chaves e credenciais no código e no histórico | Nada além dos valores de exemplo do `.env.example` |
| CA-04 | Requisição de outra origem | Sem cabeçalho de CORS que a autorize |
| CA-05 | Roteiro de todas as rotas em 360 px e em 1280 px | Sem rolagem horizontal; alvos de toque de 44 px |
| CA-06 | Celular de verdade na mesma rede: comprar um produto e abrir uma tela do administrador | Fluxo completo sem travar (feito pelo autor) |
| CA-07 | Compra e uma tarefa do administrador só com o teclado | Foco sempre visível e em ordem; diálogos devolvem o foco |
| CA-08 | Qualquer tela | Há como pular direto para o conteúdo; cada página tem título próprio na aba e um único `h1` |
| CA-09 | Medição de acessibilidade nas telas principais | Sem campo sem nome, imagem sem `alt` ou texto com contraste abaixo de 4,5:1 (3:1 no texto grande) |
| CA-10 | Cada tela com a API lenta, desligada e sem dados | Mostra carregando, erro com nova tentativa e mensagem de vazio |
| CA-11 | `GET /openapi.json` | Toda rota tem resumo e erros; rotas com corpo têm exemplo; um teste confere isso |
| CA-12 | DER e modelo lógico | Incluem o que mudou nas migrations 0003 a 0007; o autor revisa antes de substituir o `.docx` e o `.pdf` |
| CA-13 | README | Como rodar, testar, telas, rotas, decisões para a arguição (inclusive onde o carrinho vive e por quê) e roteiro de demonstração |
| CA-14 | Pendências da fase 6 | Coroação por facção, vitória do campeão na unificação, edição de lutador e facção e interino na ficha conferidos na tela |
| CA-15 | `docs/ajustes-visuais.md` | Os itens anotados estão corrigidos ou têm justificativa |
| CA-16 | Consulta de busca por nome, com a varredura sequencial desligada para o teste | O plano usa o índice criado na migration `0007` |
| CA-17 | Bordas de campo e indicador de foco | Contraste de pelo menos 3:1 com o fundo |
| CA-18 | Tab por botões, links, cartões, abas e campos | Contorno dourado visível em quem tem o foco; campo em foco não se confunde com campo com erro |
| CA-19 | Troca de página (não de filtro ou de paginação) | O foco vai para o conteúdo da nova página |
| CA-20 | Quantidade no limite, remover item do carrinho, paginação na ponta, mover e remover luta | O foco continua em um controle útil; a remoção e a nova quantidade são anunciadas |
| CA-21 | Semântica | Menu do celular anunciado como diálogo com nome e página atual marcada; abas ligadas ao painel; títulos sem pular nível; miniaturas de cartão sem repetir o nome; erro do card ligado ao campo; "1 item" no singular |
| CA-22 | Telas logadas (pedidos, perfil e administrador) | Mesma medição das telas públicas, com o login feito pelo autor; o que falhar é corrigido |
| CA-23 | Card de lutas alterado e não salvo; salvar o evento, cancelar ou voltar | A tela pede confirmação antes de descartar o card |
| CA-24 | Avançar o status de pedido com cancelamento solicitado (regra 1) | 409; a tela oferece só aceitar ou recusar; a solicitação continua |
| CA-25 | Coroar quem já é o campeão, ou o interino que já é o interino (regra 2) | 422 no campo; o histórico não muda |
| CA-26 | Salvar o card mantendo na mesma luta um lutador ou cinturão que foi desativado depois (regra 3) | Aceito; colocar um desativado em uma luta onde não estava: 422 |
| CA-27 | Editar ou reativar produto cujo estoque mudou depois que a tela foi aberta (regra 4) | 409; nada é gravado; a tela recarrega e avisa |
| CA-28 | Lista aberta em uma página além do fim | Mostra a última página com itens, ou um botão para a primeira; nunca "você não fez nenhum pedido" para quem fez |
| CA-29 | Erro de validação (valor fora da lista, data inválida ou sem fuso) | Mensagem em português; exemplos do Swagger também |
| CA-30 | Editar um evento de janeiro de 2018 sem mexer na data; abrir um pedido como administrador pelo endereço do cliente | O horário não muda; o botão "Solicitar cancelamento" não aparece |
| CA-31 | Spec 005 | Tabela de requisitos consertada (REQ-010 e CA-16) |
| CA-32 | Push no GitHub | O workflow sobe um PostgreSQL, aplica as migrations e roda o pytest; falha se um teste falhar |

## Fora do escopo

- Funcionalidades novas e os opcionais (fase 8: TOTP, endereço, painel de indicadores).
- Testes automatizados do front-end: a conferência das telas continua manual.
- Redesenho da identidade visual. Trocar o tom do vermelho usado em texto e a cor do foco é correção de contraste.
- Configuração de produção e deploy.
- Certificação WCAG: a meta é o nível AA nas telas do sistema, conferido por medição e roteiro manual.

## Decisões confirmadas

Aceitas pelo autor em 05/12/2026.

1. **Índice da busca por nome:** migration `0007` com índice `pg_trgm`, para o texto do modelo lógico ficar verdadeiro na arguição.
2. **Modelo lógico:** a atualização sai em Markdown com um novo DER; o autor revisa antes de substituir o `.docx` e o `.pdf`.
3. **Carrinho:** o comportamento não muda; a justificativa de onde ele vive vai para o README.

## Regras confirmadas

Mudam regras aprovadas nas fases 5 e 6. Valem as recomendações, aceitas em 05/12/2026.

1. **Cancelamento pendente.** Hoje "Marcar como enviado" apaga a solicitação do cliente sem aviso. Recomendação: enquanto houver solicitação, só aceitar ou recusar. Alternativa: deixar avançar, avisando no diálogo que a solicitação será recusada.
2. **Recoroar o campeão.** Hoje é aceito e parte o reinado em dois, sem volta. Recomendação: recusar quando os campeões novos forem exatamente os atuais (em duplas, a mesma facção com os mesmos membros).
3. **Lutador desativado no card (RN-07 da fase 6).** Hoje um evento antigo não pode ter o card salvo sem apagar a luta de quem se aposentou. Recomendação: quem já estava na luta pode continuar. Alternativa: manter a regra.
4. **Estoque sobrescrito.** Editar ou reativar um produto grava o estoque que estava na tela. Recomendação: a tela envia o estoque que leu, e a API recusa com 409 se ele mudou.
