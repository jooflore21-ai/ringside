import { useState } from 'react'
import { Alert, Button, FormControlLabel, MenuItem, Snackbar, Stack, Switch, TextField } from '@mui/material'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { api } from '../../api/cliente'
import { listarTudo } from '../../api/listarTudo'
import CabecalhoAdmin from '../../components/CabecalhoAdmin'
import EstadoRequisicao from '../../components/EstadoRequisicao'
import { useCarregar } from '../../hooks/useCarregar'
import { useFormulario } from '../../hooks/useFormulario'
import EditorCard from './EditorCard'
import PainelCampeao from './PainelCampeao'
import { TEMA } from './temaConfig'

// Cria e edita lutadores, facções, cinturões e eventos. Na edição, o cinturão ganha o painel do
// campeão e o evento ganha o editor do card.
export default function AdminTemaForm({ recurso }) {
  const config = TEMA[recurso]
  const { id } = useParams()
  const navigate = useNavigate()
  const local = useLocation()
  const [aviso, setAviso] = useState(local.state?.aviso ?? null)

  const { dados, carregando, erro, recarregar } = useCarregar(async (signal) => {
    const comLista = config.campos.filter((c) => c.lista)
    const [registro, ...listas] = await Promise.all([
      id ? api.get(`/admin/${recurso}/${id}`, { signal }).then((r) => r.data) : null,
      ...comLista.map((c) => listarTudo(c.lista, signal)),
    ])
    return { recurso, id, registro, listas: Object.fromEntries(comLista.map((c, i) => [c.nome, listas[i]])) }
  }, [recurso, id])
  const prontos = dados && !carregando && dados.recurso === recurso && dados.id === id

  const voltar = () => navigate(`/admin/${recurso}`)

  function salvou(registro) {
    // Evento e cinturão novos seguem para a edição, onde estão o card e o campeão.
    if (!id && (recurso === 'eventos' || recurso === 'cinturoes')) {
      navigate(`/admin/${recurso}/${registro.id}`, { replace: true, state: { aviso: config.salvo } })
    } else {
      navigate(`/admin/${recurso}`, { state: { aviso: config.salvo } })
    }
  }

  const titulo = id ? `Editar ${config.singular}` : config.novo

  return (
    <>
      <CabecalhoAdmin titulo={titulo} voltarPara={`/admin/${recurso}`} rotuloVoltar={config.plural} />
      <EstadoRequisicao carregando={carregando} erro={erro}>
        {prontos && (
          <Stack spacing={4}>
            <Formulario key={`${recurso}-${id}`} recurso={recurso} config={config} registro={dados.registro}
              listas={dados.listas} aoSalvar={salvou} aoCancelar={voltar} />
            {recurso === 'cinturoes' && dados.registro && (
              <PainelCampeao key={id} cinturao={dados.registro} />
            )}
            {recurso === 'eventos' && dados.registro && <EditorCard key={id} evento={dados.registro} />}
          </Stack>
        )}
      </EstadoRequisicao>
      {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}
      <Snackbar open={Boolean(aviso)} autoHideDuration={4000} onClose={() => setAviso(null)} message={aviso} />
    </>
  )
}

function Formulario({ recurso, config, registro, listas, aoSalvar, aoCancelar }) {
  const { formulario, aoEnviar, campo, interruptor, erroGeral, enviando } = useFormulario({
    inicial: config.valores(registro),
    validar: config.validar,
    campoDoConflito: config.conflitoEm,
    enviar: async (valores) => {
      const corpo = config.corpo(valores)
      const { data } = registro
        ? await api.put(`/${recurso}/${registro.id}`, corpo)
        : await api.post(`/${recurso}`, corpo)
      aoSalvar(data)
    },
  })

  function desenhar({ nome, rotulo, tipo, opcoes, opcional }) {
    const props = { ...campo(nome), label: rotulo, key: nome }
    if (tipo === 'longo') return <TextField {...props} key={nome} required={false} multiline minRows={3} />
    if (tipo === 'url') {
      return <TextField {...props} key={nome} required={false} type="url" autoComplete="off"
        slotProps={{ htmlInput: { autoCapitalize: 'none', spellCheck: false } }} />
    }
    if (tipo === 'datahora') {
      return <TextField {...props} key={nome} type="datetime-local" slotProps={{ inputLabel: { shrink: true } }} />
    }
    if (tipo === 'escolha') {
      return (
        <TextField {...props} key={nome} select required={!opcional}>
          {opcional && <MenuItem value="" sx={{ minHeight: 44 }}>Nenhuma</MenuItem>}
          {opcoes(listas[nome], registro).map((o) => (
            <MenuItem key={o.valor} value={o.valor} sx={{ minHeight: 44 }}>{o.rotulo}</MenuItem>
          ))}
        </TextField>
      )
    }
    return <TextField {...props} key={nome} autoComplete="off" />
  }

  return (
    <Stack component="form" ref={formulario} onSubmit={aoEnviar} noValidate spacing={2} sx={{ maxWidth: 560 }}>
      {erroGeral && <Alert severity="error" role="alert">{erroGeral}</Alert>}
      {config.campos.map(desenhar)}
      <FormControlLabel label={config.feminino ? 'Ativa' : 'Ativo'} control={<Switch {...interruptor('ativo')} />} />
      <Stack direction={{ xs: 'column-reverse', sm: 'row' }} spacing={1} justifyContent="flex-end">
        <Button onClick={aoCancelar} disabled={enviando}>Cancelar</Button>
        <Button type="submit" variant="contained" size="large" disabled={enviando}>
          {enviando ? 'Salvando…' : `Salvar ${config.singular}`}
        </Button>
      </Stack>
    </Stack>
  )
}
