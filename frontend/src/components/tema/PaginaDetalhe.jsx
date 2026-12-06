import { Box, Button, Link, Stack, Typography } from '@mui/material'
import ArrowBack from '@mui/icons-material/ArrowBack'
import { Link as RouterLink, useParams } from 'react-router-dom'
import { api } from '../../api/cliente'
import { useCarregar } from '../../hooks/useCarregar'
import CardProduto from '../CardProduto'
import EstadoRequisicao from '../EstadoRequisicao'

// Página pública de um registro: volta para a lista, trata 404 e os estados de requisição.
export default function PaginaDetalhe({ recurso, voltar, naoEncontrado, children }) {
  const { id } = useParams()
  const { dados, carregando, erro, statusErro, recarregar } = useCarregar(
    (signal) => api.get(`/${recurso}/${id}`, { signal }).then((r) => r.data), [recurso, id],
  )
  const sumiu = !carregando && (statusErro === 404 || statusErro === 422)

  return (
    <>
      <Button component={RouterLink} to={`/${recurso}`} startIcon={<ArrowBack />} sx={{ mb: 1, ml: -1 }}>{voltar}</Button>
      {sumiu ? (
        <Stack spacing={2} alignItems="flex-start">
          <Typography variant="h4" component="h1">{naoEncontrado}</Typography>
          <Typography color="text.secondary">A página pode ter saído do ar ou o endereço está incorreto.</Typography>
          <Button variant="contained" component={RouterLink} to={`/${recurso}`}>Ver a lista</Button>
        </Stack>
      ) : (
        <>
          <EstadoRequisicao carregando={carregando} erro={erro}>
            {/* Ao trocar de registro, os dados antigos não são mostrados. */}
            {dados && !carregando && children(dados)}
          </EstadoRequisicao>
          {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}
        </>
      )}
    </>
  )
}

// Nome de quem tem página pública vira link; quem foi desativado aparece só com o nome (RN-02).
export function NomeComLink({ recurso, registro }) {
  const nome = registro.nome_ringue ?? registro.nome
  if (!registro.ativo) return <span>{nome}</span>
  return (
    <Link component={RouterLink} to={`/${recurso}/${registro.id}`}
      sx={{ display: 'inline-flex', alignItems: 'center', minHeight: 44, overflowWrap: 'anywhere' }}>
      {nome}
    </Link>
  )
}

export function Secao({ titulo, vazio, mensagemVazio, children }) {
  return (
    <Box component="section">
      <Typography variant="h6" component="h2" gutterBottom>{titulo}</Typography>
      {vazio ? <Typography color="text.secondary">{mensagemVazio}</Typography> : children}
    </Box>
  )
}

export function ProdutosLigados({ titulo, produtos }) {
  if (produtos.length === 0) return null
  return (
    <Secao titulo={titulo}>
      <Box component="ul" sx={{
        listStyle: 'none', p: 0, m: 0, display: 'grid', gap: 2,
        gridTemplateColumns: { xs: 'minmax(0, 1fr)', sm: 'repeat(2, minmax(0, 1fr))', md: 'repeat(3, minmax(0, 1fr))' },
      }}>
        {produtos.map((produto) => <CardProduto key={produto.id} produto={produto} />)}
      </Box>
    </Secao>
  )
}
