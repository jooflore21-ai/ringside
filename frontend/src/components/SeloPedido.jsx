import { Chip, Stack } from '@mui/material'
import { STATUS_COR, STATUS_ROTULO } from '../validacao/pedidos'

// O texto diz o estado; a cor só reforça. A solicitação de cancelamento vem como um segundo selo.
export default function SeloPedido({ status, cancelamentoSolicitado = false }) {
  return (
    <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap">
      <Chip size="small" color={STATUS_COR[status]} variant={status === 'cancelado' ? 'outlined' : 'filled'}
        label={STATUS_ROTULO[status] ?? status} />
      {cancelamentoSolicitado && <Chip size="small" color="warning" variant="outlined" label="Cancelamento solicitado" />}
    </Stack>
  )
}
