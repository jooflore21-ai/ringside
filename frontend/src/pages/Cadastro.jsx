import { Link, TextField } from '@mui/material'
import { Link as RouterLink, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../api/cliente'
import CampoSenha from '../components/CampoSenha'
import CartaoFormulario from '../components/CartaoFormulario'
import EstadoRequisicao from '../components/EstadoRequisicao'
import { useAuth } from '../contexts/AuthContext'
import { useFormulario } from '../hooks/useFormulario'
import { validarCadastro } from '../validacao/auth'

export default function Cadastro() {
  const { logado, verificando, entrar } = useAuth()
  const local = useLocation()
  const navigate = useNavigate()
  const formulario = useFormulario({
    inicial: { nome: '', email: '', senha: '', confirmacao: '' },
    validar: validarCadastro,
    campoDoConflito: 'email',
    enviar: async ({ nome, email, senha }) => {
      // A confirmação de senha fica só no front; a API recusa campos que não conhece.
      await api.post('/auth/registro', { nome: nome.trim(), email: email.trim(), senha })
      try {
        await entrar(email.trim(), senha)
      } catch {
        // A conta já existe: se só o login falhar, não adianta repetir o cadastro.
        navigate('/login', { replace: true, state: { de: local.state?.de, email: email.trim(), contaCriada: true } })
      }
    },
  })

  if (verificando) return <EstadoRequisicao carregando />
  // Cadastro bem-sucedido já entra e volta para a página de onde a pessoa veio.
  if (logado) return <Navigate to={local.state?.de ?? '/'} replace />

  return (
    <CartaoFormulario titulo="Criar conta" formulario={formulario}
      rotuloBotao="Criar conta" rotuloEnviando="Criando conta…"
      rodape={<>Já tem conta?{' '}
        <Link component={RouterLink} to="/login" state={{ de: local.state?.de }}
          sx={{ display: 'inline-block', py: 1.25 }}>Entrar</Link></>}>
      <TextField {...formulario.campo('nome')} label="Nome" autoComplete="name" />
      <TextField {...formulario.campo('email')} label="E-mail" type="email" autoComplete="email"
        slotProps={{ htmlInput: { autoCapitalize: 'none', spellCheck: false } }} />
      <CampoSenha {...formulario.campo('senha')} label="Senha" autoComplete="new-password" />
      <CampoSenha {...formulario.campo('confirmacao')} label="Confirmar senha" autoComplete="new-password" />
    </CartaoFormulario>
  )
}
