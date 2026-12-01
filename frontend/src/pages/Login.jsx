import { Link, TextField } from '@mui/material'
import { Link as RouterLink, Navigate, useLocation } from 'react-router-dom'
import CampoSenha from '../components/CampoSenha'
import CartaoFormulario from '../components/CartaoFormulario'
import EstadoRequisicao from '../components/EstadoRequisicao'
import { useAuth } from '../contexts/AuthContext'
import { useFormulario } from '../hooks/useFormulario'
import { validarLogin } from '../validacao/auth'

function avisoDe(estado) {
  if (estado?.sessaoExpirada) return { tipo: 'warning', texto: 'Sua sessão expirou. Entre novamente.' }
  if (estado?.contaCriada) return { tipo: 'success', texto: 'Conta criada. Entre com seu e-mail e senha.' }
  return null
}

export default function Login() {
  const { logado, verificando, entrar } = useAuth()
  const local = useLocation()
  const formulario = useFormulario({
    inicial: { email: local.state?.email ?? '', senha: '' },
    validar: validarLogin,
    enviar: ({ email, senha }) => entrar(email.trim(), senha),
  })

  if (verificando) return <EstadoRequisicao carregando />
  // Vale para quem acabou de entrar e para quem já estava logado.
  if (logado) return <Navigate to={local.state?.de ?? '/'} replace />

  return (
    <CartaoFormulario titulo="Entrar" aviso={avisoDe(local.state)} formulario={formulario}
      rotuloBotao="Entrar" rotuloEnviando="Entrando…"
      rodape={<>Não tem conta?{' '}
        <Link component={RouterLink} to="/cadastro" state={{ de: local.state?.de }}
          sx={{ display: 'inline-block', py: 1.25 }}>Criar conta</Link></>}>
      <TextField {...formulario.campo('email')} label="E-mail" type="email" autoComplete="email"
        slotProps={{ htmlInput: { autoCapitalize: 'none', spellCheck: false } }} />
      <CampoSenha {...formulario.campo('senha')} label="Senha" autoComplete="current-password" />
    </CartaoFormulario>
  )
}
