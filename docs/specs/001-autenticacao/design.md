# 001 — Desenho técnico

Como a [spec](spec.md) é cumprida.

## Contrato da API

Sem prefixo de versão, como no enunciado.

| Método e rota | Acesso | Entrada | Sucesso | Erros |
| --- | --- | --- | --- | --- |
| `POST /auth/registro` | Público | `nome`, `email`, `senha` | 201 `UsuarioSaida` | 409, 422 |
| `POST /auth/login` | Público | `email`, `senha` | 200 `TokenSaida` | 401, 422 |
| `GET /auth/me` | Logado | `Authorization: Bearer <token>` | 200 `UsuarioSaida` | 401 |

- `UsuarioSaida`: `id`, `nome`, `email`, `papel`, `criado_em`.
- `TokenSaida`: `access_token`, `token_type`, `usuario`.
- Erros em Problem Details; o 422 traz `erros: [{ campo, mensagem }]`.

## Camadas

| Camada | Arquivo | Responsabilidade |
| --- | --- | --- |
| Schemas | `app/schemas/auth.py` | Validação de entrada e formato de saída |
| Repositório | `app/repositorios/usuarios.py` | Buscar por e-mail e por id, criar |
| Serviço | `app/servicos/auth.py` | Registrar, autenticar, identificar o dono do token; dono da transação |
| Dependências | `app/api/dependencias.py` | `usuario_atual` (401) e `exige_admin` (403) |
| Rotas | `app/api/rotas/rotas_auth.py` | Traduzir HTTP e chamar o serviço |
| Segurança | `app/core/seguranca.py` | bcrypt e JWT |
| Erros | `app/core/erros.py` | Problem Details e mensagens de validação em português |

## Decisões

| Decisão | Motivo |
| --- | --- |
| `EmailStr` só no cadastro; login e saída usam texto | O `EmailStr` recusa domínios reservados como `.local`, usado pelo administrador do seed |
| `HTTPBearer(auto_error=False)` | Nesta versão do FastAPI o padrão é responder 403 sem token; o requisito é 401 |
| Hash fictício quando o e-mail não existe | O tempo de resposta não revela quais e-mails têm conta |
| Checagem de e-mail no serviço **e** `UNIQUE` no banco | A checagem dá a mensagem; o banco decide a corrida entre dois cadastros |
| Token exige `exp` e `sub`, algoritmo fixado no servidor | Token sem validade é recusado |
| Nenhuma rota provisória de admin | `exige_admin` é provado por um teste que monta a própria rota |
| Token no `localStorage` | Simples para o escopo; o risco em caso de XSS é conhecido e a alternativa seria cookie `HttpOnly` com proteção contra CSRF |
| O front não decodifica o JWT | O usuário vem de `/auth/me`, a fonte confiável |

## Front-end (mobile first)

### Telas em 360 px

```
┌──────────────────────────┐   ┌──────────────────────────┐
│ RINGSIDE      Entrar  🛒 │   │ RINGSIDE        👤    🛒 │
├──────────────────────────┤   ├──────────────────────────┤
│ Entrar                   │   │        menu da conta:    │
│ [ E-mail               ] │   │        Nome              │
│ [ Senha             👁 ] │   │        Admin (só admin)  │
│ [        ENTRAR        ] │   │        Sair              │
│ Não tem conta? Cadastre  │   │                          │
└──────────────────────────┘   └──────────────────────────┘
```

- **Cadastro:** nome, e-mail, senha, confirmar senha e o botão, em uma coluna.
- **A partir de `sm` (600 px):** o formulário fica centralizado em um cartão estreito, e o nome, o link Admin e o botão Sair saem do menu para a barra.

### Peças

| Arquivo | Papel |
| --- | --- |
| `contexts/AuthContext.jsx` | Token e usuário; confirma o token em `/auth/me`; `entrar` e `sair` |
| `api/cliente.js` | Envia o token; em 401 de uma requisição autenticada, avisa o contexto |
| `components/RotaProtegida.jsx` | Espera a verificação antes de decidir; guarda a página de origem |
| `components/Layout.jsx` | Cabeçalho com menu da conta |
| `components/CartaoFormulario.jsx`, `components/CampoSenha.jsx` | Reutilizados por Login e Cadastro |
| `pages/Login.jsx`, `pages/Cadastro.jsx` | Telas |
| `validacao/auth.js` | Validação no cliente, com as mesmas regras da API |

### Estados

- Enviando: botão desativado, com indicador.
- Erro de campo (cliente ou 422): texto no próprio campo, com foco no primeiro inválido.
- Erro geral (401, 409, sem conexão): alerta acima do formulário.
- Verificando a sessão: indicador de carregamento; se a API não responder, erro com "Tentar de novo".
