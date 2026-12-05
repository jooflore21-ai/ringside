import { Box, Card, CardActionArea, Chip, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import { formatarPreco } from '../validacao/catalogo'
import ImagemProduto from './ImagemProduto'

// Mobile first: no celular é um cartão horizontal (miniatura à esquerda);
// a partir de "sm" vira um cartão vertical, com a imagem em cima.
// O cartão inteiro é um link, com 44 px ou mais de altura para o dedo.
export default function CardProduto({ produto }) {
  const esgotado = produto.estoque === 0

  return (
    <Card component="li" sx={{ height: '100%', listStyle: 'none' }}>
      <CardActionArea component={RouterLink} to={`/produtos/${produto.id}`}
        sx={{ height: '100%', display: 'flex', flexDirection: { xs: 'row', sm: 'column' },
          alignItems: { xs: 'center', sm: 'stretch' }, gap: 2, p: 1.5 }}>
        <ImagemProduto produto={produto} decorativa
          sx={{ width: { xs: 96, sm: '100%' }, height: { xs: 96, sm: 160 }, opacity: esgotado ? 0.5 : 1 }} />
        <Box sx={{ minWidth: 0, flexGrow: 1 }}>
          <Typography variant="subtitle1" component="h2" sx={{ fontWeight: 700, overflowWrap: 'break-word' }}>
            {produto.nome}
          </Typography>
          <Typography variant="body2" color="text.secondary">{produto.categoria.nome}</Typography>
          <Typography sx={{ mt: 0.5, fontWeight: 600 }}>{formatarPreco(produto.preco)}</Typography>
          {esgotado && <Chip size="small" label="Esgotado" sx={{ mt: 0.5 }} />}
        </Box>
      </CardActionArea>
    </Card>
  )
}
