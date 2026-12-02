import { useState } from 'react'
import { Alert, Box, Button, CircularProgress, Snackbar, Stack, TextField, Typography } from '@mui/material'
import { api } from '../api/cliente'
import CampoSenha from '../components/CampoSenha'
import { useAuth } from '../contexts/AuthContext'
import { useFormulario } from '../hooks/useFormulario'
import { validarPerfil, validarTrocaSenha } from '../validacao/pedidos'

function Secao({ titulo, formulario, rotulo, rotuloEnviando, children }) {
  const { enviando, erroGeral, aoEnviar } = formulario
  return (
    <Box component="section" sx={{ maxWidth: 440 }}>
      <Typography variant="h6" component="h2" gutterBottom>{titulo}</Typography>
      <Stack component="form" ref={formulario.formulario} onSubmit={aoEnviar} noValidate spacing={2}>
        {erroGeral && <Alert severity="error" role="alert">{erroGeral}</Alert>}
        {children}
        <Button type="submit" variant="contained" size="large" disabled={enviando}
          startIcon={enviando ? <CircularProgress size={18} color="inherit" aria-hidden="true" /> : null}>
          {enviando ? rotuloEnviando : rotulo}
        </Button>
      </Stack>
    </Box>
  )
}

// Edita o nome e troca a senha. O e-mail aparece só para leitura: é a identidade de login.
export default function Perfil() {
  const { usuario, atualizarUsuario } = useAuth()
  const [aviso, setAviso] = useState(null)

  const nome = useFormulario({
    inicial: { nome: usuario.nome },
    validar: validarPerfil,
    enviar: async ({ nome: novo }) => {
      const { data } = await api.patch('/usuarios/me', { nome: novo.trim() })
      atualizarUsuario(data)
      setAviso('Nome atualizado.')
    },
  })

  const senha = useFormulario({
    inicial: { senhaAtual: '', senhaNova: '', confirmacao: '' },
    validar: validarTrocaSenha,
    enviar: async ({ senhaAtual, senhaNova }) => {
      try {
        await api.put('/usuarios/me/senha', { senha_atual: senhaAtual, senha_nova: senhaNova })
      } catch (e) {
        // 403 é "senha atual incorreta": vira erro do campo certo, no formato que o formulário entende.
        if (e.response?.status === 403) {
          e.response.status = 422
          e.response.data = { erros: [{ campo: 'senhaAtual', mensagem: e.response.data?.detail }] }
        } else if (e.response?.status === 422) {
          e.response.data.erros = (e.response.data.erros ?? []).map((x) => ({
            ...x, campo: { senha_atual: 'senhaAtual', senha_nova: 'senhaNova' }[x.campo] ?? x.campo,
          }))
        }
        throw e
      }
      setAviso('Senha alterada.')
      senha.limpar()
    },
  })

  return (
    <Stack spacing={4}>
      <Typography variant="h4" component="h1">Meu perfil</Typography>
      <Secao titulo="Dados" formulario={nome} rotulo="Salvar nome" rotuloEnviando="Salvando…">
        <TextField {...nome.campo('nome')} label="Nome" autoComplete="name" />
        <TextField label="E-mail" value={usuario.email} disabled fullWidth
          helperText="O e-mail é o seu login e não pode ser alterado." />
      </Secao>
      <Secao titulo="Trocar senha" formulario={senha} rotulo="Trocar senha" rotuloEnviando="Trocando…">
        <CampoSenha {...senha.campo('senhaAtual')} label="Senha atual" autoComplete="current-password" />
        <CampoSenha {...senha.campo('senhaNova')} label="Nova senha" autoComplete="new-password" />
        <CampoSenha {...senha.campo('confirmacao')} label="Confirmar nova senha" autoComplete="new-password" />
      </Secao>
      <Snackbar open={Boolean(aviso)} autoHideDuration={4000} onClose={() => setAviso(null)} message={aviso} />
    </Stack>
  )
}
