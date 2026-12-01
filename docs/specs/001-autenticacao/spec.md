# 001 — Cadastro, login e perfis

**Requisitos:** RF01 e RF02. **Branch:** `feature/auth`.

## Objetivo

Um visitante cria a própria conta e entra no sistema. A API sabe quem está fazendo cada requisição e separa o que é de cliente do que é de administrador.

## Perfis

| Perfil | Como surge |
| --- | --- |
| Visitante | Quem ainda não entrou |
| Cliente | Criado pelo cadastro público |
| Administrador | Criado apenas pelo seed |

## Histórias

- Como **visitante**, quero criar uma conta para poder comprar.
- Como **cliente**, quero entrar e continuar logado ao recarregar a página.
- Como **cliente**, quero sair, e quero ser levado ao login quando a sessão expirar.
- Como **administrador**, quero ver o acesso à área administrativa, que os clientes não veem.

## Regras de negócio

| Regra | Descrição |
| --- | --- |
| RN-01 | `nome`: 2 a 120 caracteres, sem espaços nas pontas. |
| RN-02 | `email`: único e gravado em minúsculas. Formato validado no cadastro. |
| RN-03 | `senha`: 8 a 72 caracteres e no máximo 72 bytes (o bcrypt ignora o que passa disso; letra acentuada ocupa 2 bytes). |
| RN-04 | A senha é guardada só como hash bcrypt e nunca aparece em uma resposta. |
| RN-05 | O cadastro público sempre cria **cliente**. Campos desconhecidos, como `papel`, são recusados. |
| RN-06 | E-mail inexistente e senha errada têm a mesma resposta, em tempo parecido. |
| RN-07 | O token JWT vale 60 minutos (`JWT_EXPIRA_MINUTOS`), sem refresh token. |
| RN-08 | O usuário e o papel são conferidos no banco a cada requisição. O que está escrito no token não basta. |

## Critérios de aceite

| Código | Dado / quando | Então |
| --- | --- | --- |
| CA-01 | Cadastro com dados válidos | 201 com os dados do usuário, papel `cliente`, e-mail em minúsculas, sem senha; no banco há um hash `$2b$` |
| CA-02 | Cadastro enviando `papel` ou outro campo desconhecido | 422 e nenhum usuário criado |
| CA-03 | Cadastro com e-mail já usado, mesmo em maiúsculas ou em duas requisições simultâneas | 409 |
| CA-04 | Dados fora das regras RN-01 a RN-03 | 422 com o campo e uma mensagem em português |
| CA-05 | Login correto | 200 com `access_token`, `token_type: "bearer"` e `usuario` |
| CA-06 | Login com senha errada ou e-mail inexistente | 401 "E-mail ou senha inválidos", com corpo idêntico nos dois casos |
| CA-07 | Administrador do seed (inclusive com domínio `.local`) entra | 200 no login e no `/auth/me`, papel `admin` |
| CA-08 | `GET /auth/me` | 200 com token válido; 401 sem token, com token inválido, expirado, de outra chave ou de usuário que não existe mais |
| CA-09 | Recurso exclusivo de administrador | 401 sem token, 403 para cliente, liberado para administrador |
| CA-10 | Swagger (`/docs`) | Botão **Authorize** com Bearer e exemplos nas três rotas |
| CA-11 | Cadastro pelo front | A conta é criada, a pessoa já entra e volta para a página de onde veio |
| CA-12 | Formulários com dados inválidos | Erro ao lado do campo, vindo do cliente ou da API |
| CA-13 | App aberto com um token guardado | O token é confirmado em `/auth/me`; recarregar uma página protegida não expulsa quem está logado |
| CA-14 | A API responde 401 a uma requisição com token | Logout automático e ida para o login |
| CA-15 | Cabeçalho | Mostra o nome de quem entrou; o link Admin aparece só para administrador |
| CA-16 | Uso em 360 px e só pelo teclado | Sem rolagem horizontal, alvos de toque de 44 px e todas as ações alcançáveis |

## Fora do escopo

- Refresh token, recuperação de senha e confirmação de e-mail.
- Autenticador TOTP (opcional, fase 8).
- Editar o próprio perfil (fase 5).
- Telas e rotas administrativas (a partir da fase 2).
