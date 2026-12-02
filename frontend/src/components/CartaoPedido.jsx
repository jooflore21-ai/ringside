import { Box, Card, CardActionArea, Stack, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import { formatarPreco } from '../validacao/catalogo'
import { formatarData } from '../validacao/pedidos'
import SeloPedido from './SeloPedido'

// Uma linha das listas de pedidos, em cartão (celular primeiro). O cartão inteiro é o link.
export default function CartaoPedido({ pedido, para }) {
  return (
    <Card component="li" sx={{ listStyle: 'none' }}>
      <CardActionArea component={RouterLink} to={para} sx={{ p: 2, minHeight: 44 }}>
        <Stack direction="row" justifyContent="space-between" alignItems="baseline" spacing={2}>
          <Typography variant="subtitle1" component="h2" sx={{ fontWeight: 700 }}>Pedido {pedido.id}</Typography>
          <Typography sx={{ fontWeight: 700 }}>{formatarPreco(pedido.valor_total)}</Typography>
        </Stack>
        <Typography variant="body2" color="text.secondary">
          {formatarData(pedido.criado_em)} · {pedido.quantidade_itens} {pedido.quantidade_itens === 1 ? 'item' : 'itens'}
        </Typography>
        {pedido.cliente && (
          <Typography variant="body2" sx={{ overflowWrap: 'anywhere' }}>
            {pedido.cliente.nome} · <Box component="span" color="text.secondary">{pedido.cliente.email}</Box>
          </Typography>
        )}
        <Box sx={{ mt: 1 }}>
          <SeloPedido status={pedido.status} cancelamentoSolicitado={pedido.cancelamento_solicitado} />
        </Box>
      </CardActionArea>
    </Card>
  )
}
