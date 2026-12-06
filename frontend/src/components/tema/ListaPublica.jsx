import { useCallback } from 'react'
import { Box, Button, Stack, Typography } from '@mui/material'
import { useSearchParams } from 'react-router-dom'
import { api } from '../../api/cliente'
import { useCarregar } from '../../hooks/useCarregar'
import EstadoRequisicao from '../EstadoRequisicao'
import Paginacao from '../Paginacao'

const POR_PAGINA = 12

// Filtros e página ficam na URL: voltar, recarregar e compartilhar mostram a mesma lista.
export function useFiltrosNaUrl() {
  const [params, setParams] = useSearchParams()
  const pagina = Math.max(1, Number.parseInt(params.get('pagina') ?? '1', 10) || 1)
  const alterar = useCallback((mudancas) => {
    setParams((atuais) => {
      const novos = new URLSearchParams(atuais)
      // Mudar um filtro volta para a página 1.
      Object.entries({ pagina: '', ...mudancas }).forEach(([chave, valor]) => {
        if (valor) novos.set(chave, valor)
        else novos.delete(chave)
      })
      return novos
    }, { replace: true })
  }, [setParams])
  const limpar = () => setParams({}, { replace: true })
  return { params, pagina, alterar, limpar }
}

// Lista pública paginada: carregando, erro, vazio e a grade de cartões.
export default function ListaPublica({ titulo, url, consulta = {}, filtros, controles, item, vazio, um, varios, semLimpar, painel }) {
  const { pagina, alterar, limpar } = filtros
  const lista = useCarregar(
    (signal) => api.get(url, { params: { ...consulta, pagina, tamanho: POR_PAGINA }, signal }).then((r) => r.data),
    [url, JSON.stringify(consulta), pagina],
  )
  const itens = lista.dados?.itens ?? []
  const total = lista.dados?.total ?? 0
  const filtrando = !semLimpar && (pagina > 1 || Object.values(consulta).some(Boolean))

  return (
    <Stack spacing={2}>
      <Typography variant="h4" component="h1">{titulo}</Typography>
      {controles}
      <Typography color="text.secondary" role="status" aria-live="polite" sx={{ minHeight: 24 }}>
        {lista.dados && !lista.erro ? `${total} ${total === 1 ? um : varios}` : ''}
      </Typography>

      <Box {...painel}>
      <EstadoRequisicao carregando={lista.carregando && !lista.dados} erro={lista.erro}>
        {lista.dados && itens.length === 0 ? (
          <Stack spacing={2} alignItems="center" sx={{ py: 4 }}>
            <Typography color="text.secondary">{vazio}</Typography>
            {filtrando && <Button variant="outlined" onClick={limpar}>Limpar filtros</Button>}
          </Stack>
        ) : (
          <Box component="ul" aria-busy={lista.carregando} sx={{
            listStyle: 'none', p: 0, m: 0, display: 'grid', gap: 2,
            gridTemplateColumns: { xs: 'minmax(0, 1fr)', sm: 'repeat(2, minmax(0, 1fr))', lg: 'repeat(3, minmax(0, 1fr))' },
            opacity: lista.carregando ? 0.6 : 1,
          }}>
            {itens.map(item)}
          </Box>
        )}
      </EstadoRequisicao>
      </Box>
      {lista.erro && <Stack direction="row"><Button variant="contained" onClick={lista.recarregar}>Tentar de novo</Button></Stack>}
      {lista.dados && (
        <Paginacao pagina={pagina} total={total} tamanho={POR_PAGINA}
          aoMudar={(nova) => alterar({ pagina: nova > 1 ? String(nova) : '' })} />
      )}
    </Stack>
  )
}
