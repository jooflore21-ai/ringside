import axios from 'axios'

// Uma única instância do Axios para o app inteiro.
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000',
  timeout: 15000, // em rede móvel ruim, melhor mostrar erro do que carregar para sempre
})

// Anexa o JWT em toda requisição, se o usuário estiver logado.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// O AuthContext registra aqui o que fazer quando a API recusa o token.
let aoSessaoExpirar = () => {}
export function definirAoSessaoExpirar(acao) {
  aoSessaoExpirar = acao
}

api.interceptors.response.use(
  (resposta) => resposta,
  (erro) => {
    const enviado = erro.config?.headers?.Authorization
    const atual = localStorage.getItem('token')
    // O 401 do próprio login é senha errada. E a resposta atrasada de um token
    // antigo não pode derrubar uma sessão nova.
    const sessaoRecusada = erro.response?.status === 401 && erro.config?.url !== '/auth/login'
      && atual && enviado === `Bearer ${atual}`
    if (sessaoRecusada) aoSessaoExpirar()
    return Promise.reject(erro)
  },
)

// Transforma o Problem Details (RFC 9457) da API numa mensagem para a tela.
export function mensagemDeErro(erro) {
  const corpo = erro?.response?.data
  if (corpo?.detail) return corpo.detail
  if (erro?.request && !erro?.response) return 'Não foi possível falar com o servidor.'
  return 'Algo deu errado. Tente novamente.'
}

// Erros 422 da API, no formato { campo: mensagem }, para mostrar em cada campo.
export function errosPorCampo(erro) {
  const lista = erro?.response?.data?.erros ?? []
  return Object.fromEntries(lista.map((e) => [e.campo, e.mensagem]))
}
