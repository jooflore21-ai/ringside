import { IconButton, Stack, Typography } from '@mui/material'
import Add from '@mui/icons-material/Add'
import Remove from '@mui/icons-material/Remove'

// No limite o botão fica apagado, mas continua focável: o teclado não perde o lugar.
const limite = (noLimite) => ({ width: 44, height: 44, opacity: noLimite ? 0.4 : 1 })

// Botões de mais e menos com alvo de toque de 44 px. `maximo` já considera o estoque.
export default function SeletorQuantidade({ valor, minimo = 1, maximo, aoMudar, rotulo = 'Quantidade', desabilitado = false }) {
  return (
    <Stack direction="row" spacing={0.5} alignItems="center" role="group" aria-label={rotulo}>
      <IconButton aria-label={`Diminuir: ${rotulo}`} disabled={desabilitado} aria-disabled={valor <= minimo || undefined}
        onClick={() => valor > minimo && aoMudar(valor - 1)} sx={limite(valor <= minimo)}><Remove /></IconButton>
      <Typography role="status" aria-label={`${rotulo}: ${valor}`}
        sx={{ minWidth: 32, textAlign: 'center', fontWeight: 700 }}>{valor}</Typography>
      <IconButton aria-label={`Aumentar: ${rotulo}`} disabled={desabilitado} aria-disabled={valor >= maximo || undefined}
        onClick={() => valor < maximo && aoMudar(valor + 1)} sx={limite(valor >= maximo)}><Add /></IconButton>
    </Stack>
  )
}
