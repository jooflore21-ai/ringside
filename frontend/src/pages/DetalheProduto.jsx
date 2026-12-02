import { useState } from 'react'
import { Alert, Box, Button, Chip, IconButton, Snackbar, Stack, Typography } from '@mui/material'
import AddShoppingCart from '@mui/icons-material/AddShoppingCart'
import ArrowBack from '@mui/icons-material/ArrowBack'
import Add from '@mui/icons-material/Add'
import Remove from '@mui/icons-material/Remove'
import { Link as RouterLink, useParams } from 'react-router-dom'
import { api } from '../api/cliente'
import EstadoRequisicao from '../components/EstadoRequisicao'
import ImagemProduto from '../components/ImagemProduto'
import { useCarrinho } from '../contexts/CarrinhoContext'
import { useCarregar } from '../hooks/useCarregar'
import { formatarPreco } from '../validacao/catalogo'

const POUCAS_UNIDADES = 5

function Voltar() {
  return <Button component={RouterLink} to="/" startIcon={<ArrowBack />} sx={{ mb: 1, ml: -1 }}>Catálogo</Button>
}

export default function DetalheProduto() {
  const { id } = useParams()
  const { dados: produto, carregando, erro, statusErro, recarregar } = useCarregar(
    (signal) => api.get(`/produtos/${id}`, { signal }).then((r) => r.data), [id],
  )

  if (statusErro === 404 || (statusErro === 422 && !carregando)) {
    return (
      <>
        <Voltar />
        <Stack spacing={2} alignItems="flex-start">
          <Typography variant="h4" component="h1">Produto não encontrado</Typography>
          <Typography color="text.secondary">Ele pode ter saído da loja ou o endereço está incorreto.</Typography>
          <Button variant="contained" component={RouterLink} to="/">Ver o catálogo</Button>
        </Stack>
      </>
    )
  }

  return (
    <>
      <Voltar />
      <EstadoRequisicao carregando={carregando} erro={erro}>
        {produto && <Conteudo produto={produto} />}
      </EstadoRequisicao>
      {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}
    </>
  )
}

function Conteudo({ produto }) {
  const { itens, adicionar } = useCarrinho()
  const [quantidade, setQuantidade] = useState(1)
  const [aviso, setAviso] = useState(false)

  const noCarrinho = itens.find((i) => i.produto.id === produto.id)?.quantidade ?? 0
  const disponivel = Math.max(0, produto.estoque - noCarrinho)
  const escolhida = Math.min(quantidade, Math.max(1, disponivel))
  const esgotado = produto.estoque === 0

  function aoAdicionar() {
    adicionar(produto, escolhida)
    setQuantidade(1)
    setAviso(true)
  }

  return (
    <Stack direction={{ xs: 'column', md: 'row' }} spacing={{ xs: 2, md: 4 }}>
      <ImagemProduto produto={produto} sx={{
        width: { xs: '100%', md: 420 }, height: { xs: 240, sm: 320, md: 420 }, opacity: esgotado ? 0.5 : 1,
        fontSize: '5rem',
      }} />
      <Stack spacing={2} sx={{ minWidth: 0, flexGrow: 1 }} alignItems="flex-start">
        <Box>
          <Typography variant="h4" component="h1" sx={{ overflowWrap: 'break-word' }}>{produto.nome}</Typography>
          <Typography color="text.secondary">{produto.categoria.nome}</Typography>
        </Box>
        <Typography variant="h5" component="p" sx={{ fontWeight: 700 }}>{formatarPreco(produto.preco)}</Typography>

        {esgotado && <Chip label="Esgotado" />}
        {!esgotado && produto.estoque <= POUCAS_UNIDADES && (
          <Chip color="warning" variant="outlined"
            label={`Restam ${produto.estoque} ${produto.estoque === 1 ? 'unidade' : 'unidades'}`} />
        )}

        {produto.descricao && <Typography sx={{ whiteSpace: 'pre-line', overflowWrap: 'break-word' }}>{produto.descricao}</Typography>}

        {!esgotado && (
          <Stack direction="row" spacing={1} alignItems="center" role="group" aria-label="Quantidade">
            <IconButton aria-label="Diminuir quantidade" disabled={escolhida <= 1 || disponivel === 0}
              onClick={() => setQuantidade(escolhida - 1)}><Remove /></IconButton>
            <Typography role="status" aria-label={`Quantidade: ${escolhida}`}
              sx={{ minWidth: 32, textAlign: 'center', fontWeight: 700 }}>{escolhida}</Typography>
            <IconButton aria-label="Aumentar quantidade" disabled={escolhida >= disponivel}
              onClick={() => setQuantidade(escolhida + 1)}><Add /></IconButton>
          </Stack>
        )}

        <Button variant="contained" size="large" startIcon={<AddShoppingCart />} disabled={disponivel === 0}
          onClick={aoAdicionar} sx={{ width: { xs: '100%', sm: 'auto' } }}>
          {esgotado ? 'Esgotado' : 'Adicionar ao carrinho'}
        </Button>
        {!esgotado && disponivel === 0 && (
          <Alert severity="info">Você já tem todo o estoque deste produto no carrinho.</Alert>
        )}
        {noCarrinho > 0 && disponivel > 0 && (
          <Typography variant="body2" color="text.secondary">Você já tem {noCarrinho} no carrinho.</Typography>
        )}
      </Stack>
      <Snackbar open={aviso} autoHideDuration={4000} onClose={() => setAviso(false)} message="Adicionado ao carrinho"
        action={<Button color="inherit" size="small" component={RouterLink} to="/carrinho">Ver carrinho</Button>} />
    </Stack>
  )
}
