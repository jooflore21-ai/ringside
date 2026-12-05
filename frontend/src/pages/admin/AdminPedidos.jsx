import { Button, FormControlLabel, MenuItem, Stack, Switch, TextField } from '@mui/material'
import { useSearchParams } from 'react-router-dom'
import { api } from '../../api/cliente'
import CabecalhoAdmin from '../../components/CabecalhoAdmin'
import CartaoPedido from '../../components/CartaoPedido'
import EstadoRequisicao from '../../components/EstadoRequisicao'
import Paginacao from '../../components/Paginacao'
import { useCarregar } from '../../hooks/useCarregar'
import { STATUS_ROTULO } from '../../validacao/pedidos'

const POR_PAGINA = 10

// Todos os pedidos. Filtros e página moram na URL (?status=&pendentes=1&pagina=).
export default function AdminPedidos() {
  const [params, setParams] = useSearchParams()
  const status = STATUS_ROTULO[params.get('status')] ? params.get('status') : ''
  const pendentes = params.get('pendentes') === '1'
  const pagina = Math.max(1, Number.parseInt(params.get('pagina') ?? '1', 10) || 1)

  const { dados, carregando, erro, recarregar } = useCarregar(
    (signal) => api.get('/pedidos', {
      params: { pagina, tamanho: POR_PAGINA, status: status || undefined, cancelamento_solicitado: pendentes ? true : undefined },
      signal,
    }).then((r) => r.data),
    [pagina, status, pendentes],
  )
  const itens = dados?.itens ?? []

  // Mudar um filtro volta para a página 1.
  function alterar(mudancas) {
    const novos = { status, pendentes: pendentes ? '1' : '', ...mudancas }
    setParams(Object.fromEntries(Object.entries(novos).filter(([, v]) => v)))
  }

  return (
    <>
      <CabecalhoAdmin titulo="Pedidos" />
      <Stack component="form" role="search" aria-label="Filtrar pedidos" onSubmit={(e) => e.preventDefault()}
        direction={{ xs: 'column', sm: 'row' }} spacing={2} alignItems={{ sm: 'center' }} sx={{ mb: 2 }}>
        <TextField select label="Status" value={status} onChange={(e) => alterar({ status: e.target.value })}
          sx={{ minWidth: { sm: 240 } }} fullWidth>
          <MenuItem value="" sx={{ minHeight: 44 }}>Todos</MenuItem>
          {Object.entries(STATUS_ROTULO).map(([valor, rotulo]) => (
            <MenuItem key={valor} value={valor} sx={{ minHeight: 44 }}>{rotulo}</MenuItem>
          ))}
        </TextField>
        <FormControlLabel sx={{ minHeight: 44, mx: 0 }}
          control={<Switch checked={pendentes} onChange={(e) => alterar({ pendentes: e.target.checked ? '1' : '' })} />}
          label="Só com cancelamento solicitado" />
      </Stack>

      <EstadoRequisicao carregando={carregando && !dados} erro={erro} vazio={!erro && dados && itens.length === 0}
        mensagemVazio="Nenhum pedido encontrado.">
        <Stack component="ul" spacing={1.5} sx={{ p: 0, m: 0 }} aria-label="Pedidos">
          {itens.map((p) => <CartaoPedido key={p.id} pedido={p} para={`/admin/pedidos/${p.id}`} />)}
        </Stack>
        {dados && (
          <Paginacao pagina={pagina} total={dados.total} tamanho={POR_PAGINA}
            aoMudar={(n) => alterar({ pagina: n > 1 ? String(n) : '' })} />
        )}
      </EstadoRequisicao>
      {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}
    </>
  )
}
