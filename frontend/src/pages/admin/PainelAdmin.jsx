import { Card, CardActionArea, CardContent, Stack, Typography } from '@mui/material'
import CategoryOutlined from '@mui/icons-material/CategoryOutlined'
import Inventory2Outlined from '@mui/icons-material/Inventory2Outlined'
import ReceiptLongOutlined from '@mui/icons-material/ReceiptLongOutlined'
import { Link as RouterLink } from 'react-router-dom'

const ATALHOS = [
  { para: '/admin/categorias', titulo: 'Categorias', texto: 'Crie, renomeie, desative e reative.', Icone: CategoryOutlined },
  { para: '/admin/produtos', titulo: 'Produtos', texto: 'Preço, estoque e status de cada produto.', Icone: Inventory2Outlined },
  { para: '/admin/pedidos', titulo: 'Pedidos', texto: 'Acompanhe, mude o status e decida cancelamentos.', Icone: ReceiptLongOutlined },
]

export default function PainelAdmin() {
  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom>Administração</Typography>
      <Stack spacing={2} direction={{ xs: 'column', md: 'row' }}>
        {ATALHOS.map(({ para, titulo, texto, Icone }) => (
          <Card key={para} sx={{ flex: 1 }}>
            <CardActionArea component={RouterLink} to={para} sx={{ minHeight: 88 }}>
              <CardContent sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
                <Icone color="primary" fontSize="large" aria-hidden="true" />
                <div>
                  <Typography variant="h6" component="h2">{titulo}</Typography>
                  <Typography color="text.secondary">{texto}</Typography>
                </div>
              </CardContent>
            </CardActionArea>
          </Card>
        ))}
      </Stack>
    </>
  )
}
