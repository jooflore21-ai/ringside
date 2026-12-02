import { useState } from 'react'
import {
  Alert, Button, CircularProgress, Dialog, DialogActions, DialogContent, DialogContentText, DialogTitle,
} from '@mui/material'
import { mensagemDeErro } from '../api/cliente'

// Pede confirmação antes de uma ação que o usuário pode se arrepender de fazer.
// `aoConfirmar` é assíncrono: o diálogo só fecha se der certo; se a API recusar,
// a mensagem aparece aqui mesmo.
export default function DialogoConfirmacao({ titulo, texto, rotuloConfirmar, aoConfirmar, aoCancelar }) {
  const [enviando, setEnviando] = useState(false)
  const [erro, setErro] = useState(null)

  async function confirmar() {
    setEnviando(true)
    setErro(null)
    try {
      await aoConfirmar()
    } catch (e) {
      setErro(mensagemDeErro(e))
      setEnviando(false)
    }
  }

  return (
    <Dialog open onClose={enviando ? undefined : aoCancelar} fullWidth maxWidth="xs"
      aria-labelledby="confirmacao-titulo" aria-describedby="confirmacao-texto">
      <DialogTitle id="confirmacao-titulo">{titulo}</DialogTitle>
      <DialogContent>
        <DialogContentText id="confirmacao-texto">{texto}</DialogContentText>
        {erro && <Alert severity="error" role="alert" sx={{ mt: 2 }}>{erro}</Alert>}
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2, gap: 1 }}>
        <Button onClick={aoCancelar} disabled={enviando}>Cancelar</Button>
        <Button variant="contained" onClick={confirmar} disabled={enviando}
          startIcon={enviando ? <CircularProgress size={18} color="inherit" aria-hidden="true" /> : null}>
          {rotuloConfirmar}
        </Button>
      </DialogActions>
    </Dialog>
  )
}
