import { useEffect, useState } from 'react'
import { Alert, Box, Button, Paper, Snackbar, Stack, Typography } from '@mui/material'
import Add from '@mui/icons-material/Add'
import { Link as RouterLink, useLocation, useNavigate } from 'react-router-dom'
import { api, mensagemDeErro } from '../../api/cliente'
import CabecalhoAdmin from '../../components/CabecalhoAdmin'
import DialogoConfirmacao from '../../components/DialogoConfirmacao'
import EstadoRequisicao from '../../components/EstadoRequisicao'
import Paginacao from '../../components/Paginacao'
import SeloStatus from '../../components/SeloStatus'
import { useCarregar } from '../../hooks/useCarregar'
import { TEMA } from './temaConfig'

const POR_PAGINA = 10

// Lista administrativa de lutadores, facções, cinturões ou eventos: um cartão por registro.
export default function AdminTemaLista({ recurso }) {
  const config = TEMA[recurso]
  const local = useLocation()
  const navigate = useNavigate()
  const [pagina, setPagina] = useState(1)
  const { dados, carregando, erro, recarregar } = useCarregar(
    (signal) => api.get(`/admin/${recurso}`, { params: { pagina, tamanho: POR_PAGINA }, signal }).then((r) => r.data),
    [recurso, pagina],
  )
  const [desativando, setDesativando] = useState(null)
  const [aviso, setAviso] = useState(local.state?.aviso ?? null)
  const [erroAcao, setErroAcao] = useState(null)

  // O aviso veio do formulário; limpa o estado para não reaparecer ao recarregar a página.
  useEffect(() => {
    if (local.state?.aviso) navigate(local.pathname, { replace: true, state: null })
  }, [local.pathname, local.state, navigate])

  async function desativar() {
    await api.delete(`/${recurso}/${desativando.id}`)
    setAviso(config.desativado)
    setDesativando(null)
    recarregar()
  }

  async function reativar(item) {
    setErroAcao(null)
    try {
      // A edição substitui o registro inteiro: lê o atual e devolve com `ativo` ligado.
      const { data } = await api.get(`/admin/${recurso}/${item.id}`)
      await api.put(`/${recurso}/${item.id}`, config.corpo({ ...config.valores(data), ativo: true }))
      setAviso(config.reativado)
      recarregar()
    } catch (e) {
      setErroAcao(mensagemDeErro(e))
    }
  }

  const itens = dados?.itens ?? []

  return (
    <>
      <CabecalhoAdmin titulo={config.plural}
        acao={<Button variant="contained" startIcon={<Add />} component={RouterLink} to={`/admin/${recurso}/novo`}>
          {config.novo}</Button>} />
      {erroAcao && <Alert severity="error" role="alert" onClose={() => setErroAcao(null)} sx={{ mb: 2 }}>{erroAcao}</Alert>}

      <EstadoRequisicao carregando={carregando && !dados} erro={erro} vazio={!erro && dados && itens.length === 0}
        mensagemVazio="Nada cadastrado ainda.">
        <Stack component="ul" spacing={1.5} sx={{ listStyle: 'none', p: 0, m: 0 }}>
          {itens.map((item) => (
            <Paper key={item.id} component="li" sx={{ p: 2 }}>
              <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1} justifyContent="space-between">
                <Box sx={{ minWidth: 0 }}>
                  <Typography variant="subtitle1" component="h2" sx={{ fontWeight: 700, overflowWrap: 'break-word' }}>
                    {config.nome(item)}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ overflowWrap: 'break-word' }}>
                    {config.resumo(item)}
                  </Typography>
                  <Box sx={{ mt: 0.5 }}><SeloStatus ativo={item.ativo} /></Box>
                </Box>
                <Stack direction="row" spacing={1} alignItems="center">
                  <Button component={RouterLink} to={`/admin/${recurso}/${item.id}`}
                    aria-label={`Editar ${config.nome(item)}`}>Editar</Button>
                  {item.ativo
                    ? <Button color="inherit" onClick={() => setDesativando(item)}
                      aria-label={`Desativar ${config.nome(item)}`}>Desativar</Button>
                    : <Button onClick={() => reativar(item)} aria-label={`Reativar ${config.nome(item)}`}>Reativar</Button>}
                </Stack>
              </Stack>
            </Paper>
          ))}
        </Stack>
        {dados && <Paginacao pagina={pagina} total={dados.total} tamanho={POR_PAGINA} aoMudar={setPagina} />}
      </EstadoRequisicao>
      {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}

      {desativando && (
        <DialogoConfirmacao titulo={`Desativar ${config.singular}?`} rotuloConfirmar="Desativar"
          texto={`"${config.nome(desativando)}" sai das páginas públicas. O histórico é preservado e dá para reativar depois.`}
          aoConfirmar={desativar} aoCancelar={() => setDesativando(null)} />
      )}
      <Snackbar open={Boolean(aviso)} autoHideDuration={4000} onClose={() => setAviso(null)} message={aviso} />
    </>
  )
}
