import { IconButton, Stack, Typography } from '@mui/material'
import Add from '@mui/icons-material/Add'
import Remove from '@mui/icons-material/Remove'

// Botões de mais e menos com alvo de toque de 44 px. `maximo` já considera o estoque.
export default function SeletorQuantidade({ valor, minimo = 1, maximo, aoMudar, rotulo = 'Quantidade', desabilitado = false }) {
  return (
    <Stack direction="row" spacing={0.5} alignItems="center" role="group" aria-label={rotulo}>
      <IconButton aria-label={`Diminuir: ${rotulo}`} disabled={desabilitado || valor <= minimo}
        onClick={() => aoMudar(valor - 1)} sx={{ width: 44, height: 44 }}><Remove /></IconButton>
      <Typography role="status" aria-label={`${rotulo}: ${valor}`}
        sx={{ minWidth: 32, textAlign: 'center', fontWeight: 700 }}>{valor}</Typography>
      <IconButton aria-label={`Aumentar: ${rotulo}`} disabled={desabilitado || valor >= maximo}
        onClick={() => aoMudar(valor + 1)} sx={{ width: 44, height: 44 }}><Add /></IconButton>
    </Stack>
  )
}
