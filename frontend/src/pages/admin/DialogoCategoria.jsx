import {
  Alert, Button, CircularProgress, Dialog, DialogActions, DialogContent, DialogTitle, FormControlLabel, Switch,
  TextField, useMediaQuery,
} from '@mui/material'
import { useTheme } from '@mui/material/styles'
import { api } from '../../api/cliente'
import { useFormulario } from '../../hooks/useFormulario'
import { validarCategoria } from '../../validacao/catalogo'

// Criar e editar em um diálogo: tela cheia no celular, janela a partir de "sm".
export default function DialogoCategoria({ categoria, aoSalvar, aoCancelar }) {
  const tema = useTheme()
  const telaCheia = useMediaQuery(tema.breakpoints.down('sm'))
  const editando = Boolean(categoria)
  const { formulario, aoEnviar, campo, interruptor, erroGeral, enviando } = useFormulario({
    inicial: { nome: categoria?.nome ?? '', ativo: categoria?.ativo ?? true },
    validar: validarCategoria,
    campoDoConflito: 'nome',
    enviar: async ({ nome, ativo }) => {
      const corpo = { nome: nome.trim(), ativo }
      if (editando) await api.put(`/categorias/${categoria.id}`, corpo)
      else await api.post('/categorias', corpo)
      aoSalvar()
    },
  })

  return (
    <Dialog open onClose={enviando ? undefined : aoCancelar} fullScreen={telaCheia} fullWidth maxWidth="xs"
      aria-labelledby="dialogo-categoria-titulo">
      <form ref={formulario} onSubmit={aoEnviar} noValidate style={{ display: 'contents' }}>
        <DialogTitle id="dialogo-categoria-titulo">{editando ? 'Editar categoria' : 'Nova categoria'}</DialogTitle>
        <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: '8px !important' }}>
          {erroGeral && <Alert severity="error" role="alert">{erroGeral}</Alert>}
          <TextField {...campo('nome')} label="Nome" autoFocus autoComplete="off" />
          <FormControlLabel label="Ativa" control={<Switch {...interruptor('ativo')} />} />
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2, gap: 1 }}>
          <Button onClick={aoCancelar} disabled={enviando}>Cancelar</Button>
          <Button type="submit" variant="contained" disabled={enviando}
            startIcon={enviando ? <CircularProgress size={18} color="inherit" aria-hidden="true" /> : null}>
            {enviando ? 'Salvando…' : 'Salvar'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  )
}
