import { Card, Divider, Stack, Typography } from '@mui/material'
import { formatarPreco } from '../validacao/catalogo'

// Resumo do carrinho: quantidade, total e a ação final (`children`, o botão).
// O total é só uma prévia; o servidor recalcula ao fechar o pedido.
export default function ResumoPedido({ quantidade, totalCentavos, children }) {
  return (
    <Card sx={{ p: 2 }} component="section" aria-label="Resumo do pedido">
      <Stack spacing={1.5}>
        <Stack direction="row" justifyContent="space-between">
          <Typography color="text.secondary">{quantidade} {quantidade === 1 ? 'item' : 'itens'}</Typography>
        </Stack>
        <Divider />
        <Stack direction="row" justifyContent="space-between" alignItems="baseline">
          <Typography variant="h6" component="p">Total</Typography>
          <Typography variant="h5" component="p" sx={{ fontWeight: 800 }} aria-live="polite">
            {formatarPreco(totalCentavos / 100)}
          </Typography>
        </Stack>
        {children}
      </Stack>
    </Card>
  )
}
