import { Box, Card, CardActionArea, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import ImagemProduto from '../ImagemProduto'

// Cartão de lutador, facção, cinturão ou evento: horizontal no celular e na grade.
// O cartão inteiro é um link. Sem `imagem`, fica só o texto.
export default function CartaoTema({ para, titulo, imagem, children }) {
  return (
    <Card component="li" sx={{ height: '100%', listStyle: 'none' }}>
      <CardActionArea component={RouterLink} to={para}
        sx={{ height: '100%', minHeight: 88, display: 'flex', justifyContent: 'flex-start', gap: 2, p: 1.5 }}>
        {imagem !== undefined && (
          <ImagemProduto decorativa produto={{ nome: titulo, imagem_url: imagem }} sx={{ width: 80, height: 80 }} />
        )}
        <Box sx={{ minWidth: 0, flexGrow: 1 }}>
          <Typography variant="subtitle1" component="h2" sx={{ fontWeight: 700, overflowWrap: 'break-word' }}>
            {titulo}
          </Typography>
          {children}
        </Box>
      </CardActionArea>
    </Card>
  )
}
