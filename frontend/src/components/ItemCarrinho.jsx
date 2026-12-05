import { Alert, Box, Card, IconButton, Link, Stack, Typography } from '@mui/material'
import DeleteOutline from '@mui/icons-material/DeleteOutline'
import { Link as RouterLink } from 'react-router-dom'
import { formatarPreco } from '../validacao/catalogo'
import ImagemProduto from './ImagemProduto'
import SeletorQuantidade from './SeletorQuantidade'

// Um item do carrinho. `avisos` é uma lista de { gravidade, texto } sobre este item.
export default function ItemCarrinho({ item, avisos = [], indisponivel = false, aoAlterar, aoRemover, desabilitado }) {
  const { produto, quantidade } = item
  const subtotal = (Math.round(Number(produto.preco) * 100) * quantidade) / 100

  return (
    <Card component="li" sx={{ listStyle: 'none', p: 1.5 }}>
      <Stack direction="row" spacing={1.5}>
        <ImagemProduto decorativa produto={produto} sx={{ width: 72, height: 72, opacity: indisponivel ? 0.5 : 1 }} />
        <Box sx={{ minWidth: 0, flexGrow: 1 }}>
          <Link component={RouterLink} to={`/produtos/${produto.id}`} underline="hover" color="inherit"
            sx={{ fontWeight: 700, overflowWrap: 'anywhere', display: 'inline-block' }}>
            {produto.nome}
          </Link>
          <Typography variant="body2" color="text.secondary">{formatarPreco(produto.preco)} cada</Typography>
        </Box>
        <IconButton aria-label={`Remover ${produto.nome} do carrinho`} onClick={aoRemover} disabled={desabilitado}
          sx={{ width: 44, height: 44, alignSelf: 'flex-start' }}>
          <DeleteOutline />
        </IconButton>
      </Stack>

      {avisos.length > 0 && (
        <Stack spacing={1} sx={{ mt: 1.5 }}>
          {avisos.map((a) => <Alert key={a.texto} severity={a.gravidade} role="alert">{a.texto}</Alert>)}
        </Stack>
      )}

      <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mt: 1 }}>
        {indisponivel
          ? <Typography color="text.secondary">Remova este item para continuar.</Typography>
          : <SeletorQuantidade valor={quantidade} maximo={produto.estoque} rotulo={`Quantidade de ${produto.nome}`}
              aoMudar={aoAlterar} desabilitado={desabilitado} />}
        <Typography sx={{ fontWeight: 700 }}>{formatarPreco(subtotal)}</Typography>
      </Stack>
    </Card>
  )
}
