import { useState } from 'react'
import { Alert, Button, Paper, Snackbar, Stack, Typography } from '@mui/material'
import Add from '@mui/icons-material/Add'
import { api, mensagemDeErro } from '../../api/cliente'
import CabecalhoAdmin from '../../components/CabecalhoAdmin'
import DialogoConfirmacao from '../../components/DialogoConfirmacao'
import EstadoRequisicao from '../../components/EstadoRequisicao'
import SeloStatus from '../../components/SeloStatus'
import { useCarregar } from '../../hooks/useCarregar'
import DialogoCategoria from './DialogoCategoria'

export default function AdminCategorias() {
  const { dados, carregando, erro, recarregar } = useCarregar(
    (signal) => api.get('/admin/categorias', { signal }).then((r) => r.data),
  )
  // `edicao`: null (fechado), {} (nova) ou a categoria em edição.
  const [edicao, setEdicao] = useState(null)
  const [desativando, setDesativando] = useState(null)
  const [aviso, setAviso] = useState(null)
  const [erroAcao, setErroAcao] = useState(null)

  function salvou() {
    setAviso(edicao?.id ? 'Categoria atualizada.' : 'Categoria criada.')
    setEdicao(null)
    recarregar()
  }

  async function desativar() {
    await api.delete(`/categorias/${desativando.id}`)
    setAviso('Categoria desativada.')
    setDesativando(null)
    recarregar()
  }

  async function reativar(categoria) {
    setErroAcao(null)
    try {
      await api.put(`/categorias/${categoria.id}`, { nome: categoria.nome, ativo: true })
      setAviso('Categoria reativada.')
      recarregar()
    } catch (e) {
      setErroAcao(mensagemDeErro(e))
    }
  }

  return (
    <>
      <CabecalhoAdmin titulo="Categorias"
        acao={<Button variant="contained" startIcon={<Add />} onClick={() => setEdicao({})}>Nova categoria</Button>} />
      {erroAcao && <Alert severity="error" role="alert" onClose={() => setErroAcao(null)} sx={{ mb: 2 }}>{erroAcao}</Alert>}

      <EstadoRequisicao carregando={carregando && !dados} erro={erro} vazio={!erro && dados?.length === 0}
        mensagemVazio="Nenhuma categoria ainda. Crie a primeira.">
        <Stack component="ul" spacing={1.5} sx={{ listStyle: 'none', p: 0, m: 0, maxWidth: 720 }}>
          {(dados ?? []).map((categoria) => (
            <Paper key={categoria.id} component="li" sx={{ p: 2 }}>
              <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between"
                sx={{ mb: 1 }}>
                <Typography variant="subtitle1" component="h2" sx={{ fontWeight: 700, overflowWrap: 'anywhere' }}>
                  {categoria.nome}
                </Typography>
                <SeloStatus ativo={categoria.ativo} />
              </Stack>
              <Stack direction="row" spacing={1}>
                <Button onClick={() => setEdicao(categoria)} aria-label={`Editar ${categoria.nome}`}>Editar</Button>
                {categoria.ativo
                  ? <Button color="inherit" onClick={() => setDesativando(categoria)}
                    aria-label={`Desativar ${categoria.nome}`}>Desativar</Button>
                  : <Button onClick={() => reativar(categoria)} aria-label={`Reativar ${categoria.nome}`}>Reativar</Button>}
              </Stack>
            </Paper>
          ))}
        </Stack>
      </EstadoRequisicao>
      {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}

      {edicao && <DialogoCategoria categoria={edicao.id ? edicao : null} aoSalvar={salvou}
        aoCancelar={() => setEdicao(null)} />}
      {desativando && (
        <DialogoConfirmacao titulo="Desativar categoria?" rotuloConfirmar="Desativar"
          texto={`"${desativando.nome}" deixa de aparecer na loja. Você pode reativá-la depois.`}
          aoConfirmar={desativar} aoCancelar={() => setDesativando(null)} />
      )}
      <Snackbar open={Boolean(aviso)} autoHideDuration={4000} onClose={() => setAviso(null)} message={aviso} />
    </>
  )
}
