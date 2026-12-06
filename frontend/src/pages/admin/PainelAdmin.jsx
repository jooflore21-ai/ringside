import { Box, Card, CardActionArea, CardContent, Typography } from '@mui/material'
import CategoryOutlined from '@mui/icons-material/CategoryOutlined'
import EmojiEventsOutlined from '@mui/icons-material/EmojiEventsOutlined'
import EventOutlined from '@mui/icons-material/EventOutlined'
import GroupsOutlined from '@mui/icons-material/GroupsOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import Inventory2Outlined from '@mui/icons-material/Inventory2Outlined'
import ReceiptLongOutlined from '@mui/icons-material/ReceiptLongOutlined'
import { Link as RouterLink } from 'react-router-dom'

const ATALHOS = [
  { para: '/admin/categorias', titulo: 'Categorias', texto: 'Crie, renomeie, desative e reative.', Icone: CategoryOutlined },
  { para: '/admin/produtos', titulo: 'Produtos', texto: 'Preço, estoque e status de cada produto.', Icone: Inventory2Outlined },
  { para: '/admin/pedidos', titulo: 'Pedidos', texto: 'Acompanhe, mude o status e decida cancelamentos.', Icone: ReceiptLongOutlined },
  { para: '/admin/eventos', titulo: 'Eventos', texto: 'Datas, locais e o card de lutas.', Icone: EventOutlined },
  { para: '/admin/lutadores', titulo: 'Lutadores', texto: 'Elenco, alinhamento e facção.', Icone: PersonOutlined },
  { para: '/admin/faccoes', titulo: 'Facções', texto: 'Os grupos do elenco.', Icone: GroupsOutlined },
  { para: '/admin/cinturoes', titulo: 'Cinturões', texto: 'Coroe campeões e deixe títulos vagos.', Icone: EmojiEventsOutlined },
]

export default function PainelAdmin() {
  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom>Administração</Typography>
      <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: 'minmax(0, 1fr)', sm: 'repeat(2, 1fr)', lg: 'repeat(3, 1fr)' } }}>
        {ATALHOS.map(({ para, titulo, texto, Icone }) => (
          <Card key={para}>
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
      </Box>
    </>
  )
}
