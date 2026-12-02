import { useCallback } from 'react'
import { Box, Button, Stack, Typography } from '@mui/material'
import { useSearchParams } from 'react-router-dom'
import { api } from '../api/cliente'
import CardProduto from '../components/CardProduto'
import EstadoRequisicao from '../components/EstadoRequisicao'
import FiltrosCatalogo from '../components/FiltrosCatalogo'
import Paginacao from '../components/Paginacao'
import { useCarregar } from '../hooks/useCarregar'

const POR_PAGINA = 12

// Página inicial. Busca, categoria e página ficam na URL (?busca=&categoria=&pagina=):
// voltar, recarregar e compartilhar o link mostram a mesma lista.
export default function Catalogo() {
  const [params, setParams] = useSearchParams()
  const busca = params.get('busca') ?? ''
  const categoria = params.get('categoria') ?? ''
  const pagina = Math.max(1, Number.parseInt(params.get('pagina') ?? '1', 10) || 1)

  // Muda um filtro e volta para a página 1 (a página antiga pode nem existir mais).
  const alterar = useCallback((mudancas) => {
    setParams((atuais) => {
      const novos = new URLSearchParams(atuais)
      Object.entries({ pagina: '', ...mudancas }).forEach(([chave, valor]) => {
        if (valor) novos.set(chave, valor)
        else novos.delete(chave)
      })
      return novos
    }, { replace: true })
  }, [setParams])
  const aoMudarBusca = useCallback((valor) => alterar({ busca: valor }), [alterar])
  const aoMudarCategoria = useCallback((valor) => alterar({ categoria: valor }), [alterar])

  const categorias = useCarregar((signal) => api.get('/categorias', { signal }).then((r) => r.data))
  const lista = useCarregar(
    (signal) => api.get('/produtos', {
      params: { busca: busca || undefined, categoria: categoria || undefined, pagina, tamanho: POR_PAGINA },
      signal,
    }).then((r) => r.data),
    [busca, categoria, pagina],
  )

  const itens = lista.dados?.itens ?? []
  const total = lista.dados?.total ?? 0
  const filtrando = Boolean(busca || categoria)
  const vazio = !lista.erro && lista.dados && itens.length === 0

  return (
    <Stack spacing={2}>
      <Typography variant="h4" component="h1">Catálogo</Typography>
      <FiltrosCatalogo busca={busca} categoria={categoria} categorias={categorias.dados ?? []}
        aoMudarBusca={aoMudarBusca} aoMudarCategoria={aoMudarCategoria} />

      {/* Anunciado a leitores de tela a cada nova busca. */}
      <Typography color="text.secondary" role="status" aria-live="polite" sx={{ minHeight: 24 }}>
        {lista.dados && !lista.erro ? `${total} ${total === 1 ? 'produto' : 'produtos'}` : ''}
      </Typography>

      <EstadoRequisicao carregando={lista.carregando && !lista.dados} erro={lista.erro}>
        {vazio ? (
          <Stack spacing={2} alignItems="center" sx={{ py: 4 }}>
            <Typography color="text.secondary">Nenhum produto encontrado.</Typography>
            {(filtrando || pagina > 1) && (
              <Button variant="outlined" onClick={() => setParams({}, { replace: true })}>Limpar filtros</Button>
            )}
          </Stack>
        ) : (
          <Box component="ul" aria-busy={lista.carregando} sx={{
            listStyle: 'none', p: 0, m: 0, display: 'grid', gap: 2,
            gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, 1fr)', md: 'repeat(3, 1fr)', lg: 'repeat(4, 1fr)' },
            opacity: lista.carregando ? 0.6 : 1,
          }}>
            {itens.map((produto) => <CardProduto key={produto.id} produto={produto} />)}
          </Box>
        )}
      </EstadoRequisicao>
      {lista.erro && (
        <Stack direction="row"><Button variant="contained" onClick={lista.recarregar}>Tentar de novo</Button></Stack>
      )}

      {lista.dados && (
        <Paginacao pagina={pagina} total={total} tamanho={POR_PAGINA}
          aoMudar={(nova) => alterar({ pagina: nova > 1 ? String(nova) : '' })} />
      )}
    </Stack>
  )
}
