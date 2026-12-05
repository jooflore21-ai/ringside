import { Button, Stack, Typography } from '@mui/material'
import { Link as RouterLink, useSearchParams } from 'react-router-dom'
import { api } from '../api/cliente'
import CartaoPedido from '../components/CartaoPedido'
import EstadoRequisicao from '../components/EstadoRequisicao'
import Paginacao from '../components/Paginacao'
import { useCarregar } from '../hooks/useCarregar'

const POR_PAGINA = 10

// Histórico do próprio cliente. A página mora na URL (?pagina=).
export default function MeusPedidos() {
  const [params, setParams] = useSearchParams()
  const pagina = Math.max(1, Number.parseInt(params.get('pagina') ?? '1', 10) || 1)
  const { dados, carregando, erro, recarregar } = useCarregar(
    (signal) => api.get('/pedidos/meus', { params: { pagina, tamanho: POR_PAGINA }, signal }).then((r) => r.data),
    [pagina],
  )
  const itens = dados?.itens ?? []

  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom>Meus pedidos</Typography>
      <EstadoRequisicao carregando={carregando && !dados} erro={erro} vazio={!erro && dados && itens.length === 0}
        mensagemVazio="Você ainda não fez nenhum pedido.">
        <Stack component="ul" spacing={1.5} sx={{ p: 0, m: 0 }} aria-label="Pedidos">
          {itens.map((p) => <CartaoPedido key={p.id} pedido={p} para={`/meus-pedidos/${p.id}`} />)}
        </Stack>
        {dados && (
          <Paginacao pagina={pagina} total={dados.total} tamanho={POR_PAGINA}
            aoMudar={(n) => setParams(n > 1 ? { pagina: String(n) } : {})} />
        )}
      </EstadoRequisicao>
      {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}
      {dados && itens.length === 0 && (
        <Button sx={{ mt: 2 }} variant="contained" component={RouterLink} to="/">Ver o catálogo</Button>
      )}
    </>
  )
}
