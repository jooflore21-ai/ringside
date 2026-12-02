import { Alert, Button, Card, Divider, Stack, Typography } from '@mui/material'
import CheckCircleOutline from '@mui/icons-material/CheckCircleOutline'
import { Link as RouterLink, Navigate, useLocation } from 'react-router-dom'
import { formatarPreco } from '../validacao/catalogo'

// O pedido chega pelo estado da navegação (spec 004). Recarregar a página perde o
// estado e volta ao catálogo: consultar pedidos antigos é da fase 5 ("Meus pedidos").
export default function PedidoConfirmado() {
  const { state } = useLocation()
  const pedido = state?.pedido
  if (!pedido) return <Navigate to="/" replace />

  return (
    <Stack spacing={2}>
      <Stack direction="row" spacing={1} alignItems="center">
        <CheckCircleOutline color="success" aria-hidden="true" />
        <Typography variant="h4" component="h1">Pedido {pedido.id} recebido</Typography>
      </Stack>
      <Alert severity="info">Status: aguardando pagamento.</Alert>

      <Card sx={{ p: 2 }}>
        <Stack component="ul" spacing={1.5} sx={{ p: 0, m: 0, listStyle: 'none' }} aria-label="Itens do pedido">
          {pedido.itens.map((i) => (
            <li key={i.produto_id}>
              <Stack direction="row" justifyContent="space-between" spacing={2}>
                <Typography sx={{ minWidth: 0, overflowWrap: 'anywhere' }}>
                  {i.quantidade} × {i.nome}
                  <Typography component="span" variant="body2" color="text.secondary"> ({formatarPreco(i.preco_unitario)} cada)</Typography>
                </Typography>
                <Typography sx={{ fontWeight: 600, whiteSpace: 'nowrap' }}>{formatarPreco(i.subtotal)}</Typography>
              </Stack>
            </li>
          ))}
        </Stack>
        <Divider sx={{ my: 1.5 }} />
        <Stack direction="row" justifyContent="space-between" alignItems="baseline">
          <Typography variant="h6" component="p">Total</Typography>
          <Typography variant="h5" component="p" sx={{ fontWeight: 800 }}>{formatarPreco(pedido.valor_total)}</Typography>
        </Stack>
      </Card>

      <Stack spacing={1.5} direction={{ xs: 'column', sm: 'row' }}>
        <Button variant="contained" size="large" component={RouterLink} to={`/meus-pedidos/${pedido.id}`}>
          Ver o pedido
        </Button>
        <Button variant="outlined" size="large" component={RouterLink} to="/">Continuar comprando</Button>
      </Stack>
    </Stack>
  )
}
