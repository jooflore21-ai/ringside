import { useState } from 'react'
import { Alert, Box, Button, Card, Divider, Snackbar, Stack, Typography } from '@mui/material'
import ArrowBack from '@mui/icons-material/ArrowBack'
import { Link as RouterLink, useParams } from 'react-router-dom'
import { api, mensagemDeErro } from '../api/cliente'
import DialogoConfirmacao from '../components/DialogoConfirmacao'
import EstadoRequisicao from '../components/EstadoRequisicao'
import SeloPedido from '../components/SeloPedido'
import { useCarregar } from '../hooks/useCarregar'
import { formatarPreco } from '../validacao/catalogo'
import { ACAO_STATUS, formatarData } from '../validacao/pedidos'

// Um só componente para as duas telas: do cliente (/meus-pedidos/:id) e do administrador
// (/admin/pedidos/:id). O que muda é quem manda na tela: a API diz o que cada um pode fazer.
export default function DetalhePedido({ admin = false }) {
  const { id } = useParams()
  const voltar = admin ? { para: '/admin/pedidos', rotulo: 'Pedidos' } : { para: '/meus-pedidos', rotulo: 'Meus pedidos' }
  const { dados: pedido, carregando, erro, statusErro, recarregar } = useCarregar(
    (signal) => api.get(`/pedidos/${id}`, { signal }).then((r) => r.data), [id],
  )
  const [atual, setAtual] = useState(null) // pedido devolvido por uma ação, mais novo que o carregado
  const [dialogo, setDialogo] = useState(null) // { tipo, titulo, texto, rotulo, chamar }
  const [aviso, setAviso] = useState(null)
  const [erroAcao, setErroAcao] = useState(null)

  const mostrado = atual ?? pedido

  const Voltar = (
    <Button component={RouterLink} to={voltar.para} startIcon={<ArrowBack />} sx={{ mb: 1, ml: -1 }}>
      {voltar.rotulo}
    </Button>
  )

  if (statusErro === 404 || statusErro === 403 || (statusErro === 422 && !carregando)) {
    return (
      <>
        {Voltar}
        <Stack spacing={2} alignItems="flex-start">
          <Typography variant="h4" component="h1">Pedido não encontrado</Typography>
          <Typography color="text.secondary">
            {statusErro === 403 ? 'Este pedido pertence a outra conta.' : 'O número pode estar incorreto.'}
          </Typography>
          <Button variant="contained" component={RouterLink} to={voltar.para}>{voltar.rotulo}</Button>
        </Stack>
      </>
    )
  }

  // Cada ação devolve o pedido já atualizado; o diálogo só fecha se der certo.
  function acao(tipo, rotulo, titulo, texto, chamar, mensagem) {
    return { tipo, rotulo, titulo, texto, chamar, mensagem }
  }

  const prefixo = `/pedidos/${id}`
  const acoes = {
    solicitar: acao('solicitar', 'Solicitar cancelamento', 'Solicitar o cancelamento?',
      'O administrador vai analisar o pedido. Enquanto isso, ele segue como está.',
      () => api.post(`${prefixo}/cancelamento`), 'Cancelamento solicitado.'),
    recusar: acao('recusar', 'Recusar', 'Recusar o cancelamento?',
      'O pedido segue como estava e o cliente pode pedir de novo.',
      () => api.post(`${prefixo}/cancelamento/recusar`), 'Solicitação recusada.'),
  }
  const mudar = (status) => acao(status, ACAO_STATUS[status],
    status === 'cancelado' ? 'Cancelar o pedido?' : `${ACAO_STATUS[status]}?`,
    status === 'cancelado'
      ? 'Os itens voltam ao estoque. Não dá para desfazer.'
      : 'O cliente vê o novo status no histórico dele.',
    () => api.patch(`${prefixo}/status`, { status }),
    status === 'cancelado' ? 'Pedido cancelado e estoque devolvido.' : 'Status atualizado.')

  async function confirmar() {
    const { chamar, mensagem } = dialogo
    setErroAcao(null)
    const { data } = await chamar() // se a API recusar, o diálogo mostra a mensagem e continua aberto
    setAtual(data)
    setAviso(mensagem)
    setDialogo(null)
  }

  async function aoFalharTransicao(e) {
    // Outro administrador pode ter mudado o pedido antes: recarrega e mostra o estado novo.
    setErroAcao(mensagemDeErro(e))
    recarregar()
    setAtual(null)
  }

  return (
    <>
      {Voltar}
      <EstadoRequisicao carregando={carregando && !mostrado} erro={erro}>
        {mostrado && (
          <Stack spacing={2}>
            <Typography variant="h4" component="h1">Pedido {mostrado.id}</Typography>
            <Box>
              <SeloPedido status={mostrado.status} cancelamentoSolicitado={mostrado.cancelamento_solicitado} />
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>{formatarData(mostrado.criado_em)}</Typography>
              {admin && mostrado.cliente && (
                <Typography sx={{ overflowWrap: 'anywhere' }}>
                  {mostrado.cliente.nome} · <Box component="span" color="text.secondary">{mostrado.cliente.email}</Box>
                </Typography>
              )}
            </Box>

            {mostrado.cancelamento_solicitado && !admin && (
              <Alert severity="info">Você pediu o cancelamento. Aguarde a resposta da loja.</Alert>
            )}
            {mostrado.cancelamento_solicitado && admin && (
              <Alert severity="warning">O cliente pediu o cancelamento deste pedido.</Alert>
            )}
            {erroAcao && <Alert severity="error" role="alert" onClose={() => setErroAcao(null)}>{erroAcao}</Alert>}

            <Card sx={{ p: 2 }}>
              <Stack component="ul" spacing={1.5} sx={{ p: 0, m: 0, listStyle: 'none' }} aria-label="Itens do pedido">
                {mostrado.itens.map((i) => (
                  <li key={i.produto_id}>
                    <Stack direction="row" justifyContent="space-between" spacing={2}>
                      <Typography sx={{ minWidth: 0, overflowWrap: 'anywhere' }}>
                        {i.quantidade} × {i.nome}
                        <Typography component="span" variant="body2" color="text.secondary">
                          {' '}({formatarPreco(i.preco_unitario)} cada)
                        </Typography>
                      </Typography>
                      <Typography sx={{ fontWeight: 600, whiteSpace: 'nowrap' }}>{formatarPreco(i.subtotal)}</Typography>
                    </Stack>
                  </li>
                ))}
              </Stack>
              <Divider sx={{ my: 1.5 }} />
              <Stack direction="row" justifyContent="space-between" alignItems="baseline">
                <Typography variant="h6" component="p">Total</Typography>
                <Typography variant="h5" component="p" sx={{ fontWeight: 800 }}>{formatarPreco(mostrado.valor_total)}</Typography>
              </Stack>
            </Card>

            <Stack spacing={1.5} direction={{ xs: 'column', sm: 'row' }} useFlexGap flexWrap="wrap">
              {!admin && mostrado.pode_solicitar_cancelamento && (
                <Button variant="outlined" color="inherit" size="large" onClick={() => setDialogo(acoes.solicitar)}>
                  Solicitar cancelamento
                </Button>
              )}
              {admin && mostrado.cancelamento_solicitado && (
                <>
                  <Button variant="contained" size="large" onClick={() => setDialogo(mudar('cancelado'))}>
                    Aceitar cancelamento
                  </Button>
                  <Button variant="outlined" color="inherit" size="large" onClick={() => setDialogo(acoes.recusar)}>
                    Recusar
                  </Button>
                </>
              )}
              {admin && (mostrado.permitidos ?? [])
                .filter((s) => !(s === 'cancelado' && mostrado.cancelamento_solicitado))
                .map((s) => (
                  <Button key={s} size="large" variant={s === 'cancelado' ? 'outlined' : 'contained'}
                    color={s === 'cancelado' ? 'inherit' : 'primary'} onClick={() => setDialogo(mudar(s))}>
                    {ACAO_STATUS[s]}
                  </Button>
                ))}
            </Stack>
          </Stack>
        )}
      </EstadoRequisicao>
      {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}

      {dialogo && (
        <DialogoConfirmacao titulo={dialogo.titulo} texto={dialogo.texto} rotuloConfirmar={dialogo.rotulo}
          aoConfirmar={async () => {
            try {
              await confirmar()
            } catch (e) {
              if (e.response?.status === 409) {
                setDialogo(null)
                await aoFalharTransicao(e)
                return
              }
              throw e
            }
          }}
          aoCancelar={() => setDialogo(null)} />
      )}
      <Snackbar open={Boolean(aviso)} autoHideDuration={4000} onClose={() => setAviso(null)} message={aviso} />
    </>
  )
}
