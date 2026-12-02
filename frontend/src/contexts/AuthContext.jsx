import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, definirAoSessaoExpirar, mensagemDeErro } from '../api/cliente'

const AuthContext = createContext(null)

// O front não lê o conteúdo do JWT: quem diz se o token vale, e quem é o usuário,
// é a API (/auth/me). Esconder menus é só experiência de uso; o acesso é decidido
// no back-end, com 401 e 403.
export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null)
  const [verificando, setVerificando] = useState(() => Boolean(localStorage.getItem('token')))
  const [erroSessao, setErroSessao] = useState(null)
  // Verdadeiro quando a API recusou o token em uso; a rota protegida repassa o aviso ao login.
  const [sessaoExpirada, setSessaoExpirada] = useState(false)
  const navigate = useNavigate()

  const sair = useCallback(() => {
    localStorage.removeItem('token')
    setUsuario(null)
    setErroSessao(null)
    setSessaoExpirada(false)
  }, [])

  // Precisa vir antes da verificação abaixo, para o primeiro 401 já ser tratado.
  useEffect(() => {
    definirAoSessaoExpirar(() => {
      sair()
      setSessaoExpirada(true)
      const { pathname, search } = window.location
      if (pathname !== '/login') {
        navigate('/login', { replace: true, state: { de: pathname + search, sessaoExpirada: true } })
      }
    })
  }, [navigate, sair])

  // Confirma na API o token guardado no navegador.
  const verificar = useCallback(async () => {
    if (!localStorage.getItem('token')) return
    setVerificando(true)
    setErroSessao(null)
    try {
      const { data } = await api.get('/auth/me')
      setUsuario(data)
    } catch (erro) {
      // O 401 já foi tratado pelo interceptor. Outros erros (API fora do ar)
      // não apagam o token: a pessoa pode tentar de novo.
      if (erro.response?.status !== 401) setErroSessao(mensagemDeErro(erro))
    } finally {
      setVerificando(false)
    }
  }, [])

  useEffect(() => {
    verificar()
  }, [verificar])

  const entrar = useCallback(async (email, senha) => {
    const { data } = await api.post('/auth/login', { email, senha })
    localStorage.setItem('token', data.access_token)
    setErroSessao(null)
    setSessaoExpirada(false)
    setUsuario(data.usuario)
  }, [])

  const valor = useMemo(() => ({
    usuario,
    logado: Boolean(usuario),
    ehAdmin: usuario?.papel === 'admin',
    verificando,
    erroSessao,
    sessaoExpirada,
    verificar,
    entrar,
    sair,
    atualizarUsuario: setUsuario, // o perfil devolve o usuário já com o nome novo
  }), [usuario, verificando, erroSessao, sessaoExpirada, verificar, entrar, sair])

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
