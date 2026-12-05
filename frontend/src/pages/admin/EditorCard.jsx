import { useEffect, useRef, useState } from 'react'
import { Alert, Button, IconButton, MenuItem, Paper, Snackbar, Stack, TextField, Typography } from '@mui/material'
import Add from '@mui/icons-material/Add'
import ArrowDownward from '@mui/icons-material/ArrowDownward'
import ArrowUpward from '@mui/icons-material/ArrowUpward'
import Delete from '@mui/icons-material/DeleteOutline'
import { api, errosPorCampo, mensagemDeErro } from '../../api/cliente'
import { listarTudo } from '../../api/listarTudo'
import EstadoRequisicao from '../../components/EstadoRequisicao'
import { useCarregar } from '../../hooks/useCarregar'
import { MAXIMO_DE_LUTAS, PARTICIPANTES_POR_TIPO, TIPO_LUTA_ROTULO } from '../../validacao/tema'

const vagas = (tipo, ids = []) => Array.from({ length: PARTICIPANTES_POR_TIPO[tipo] }, (_, i) => ids[i] ?? '')

// Em duplas as quatro vagas são os dois times: as duas primeiras no A, as outras no B.
const rotuloDaVaga = (tipo, i) => (
  tipo === 'duplas' ? `Time ${i < 2 ? 'A' : 'B'} · lutador ${(i % 2) + 1}` : `Lutador ${i + 1}`
)
const corpoDa = ({ tipo, lutadores, cinturao }) => ({
  tipo,
  ...(tipo === 'duplas' ? { times: [lutadores.slice(0, 2), lutadores.slice(2)] } : { lutador_ids: lutadores }),
  cinturao_id: cinturao || null,
})

function problemaDa(luta) {
  if (luta.lutadores.some((id) => !id)) return { lutador_ids: 'Escolha todos os lutadores.' }
  if (new Set(luta.lutadores).size !== luta.lutadores.length) return { lutador_ids: 'Um lutador aparece mais de uma vez.' }
  return null
}

// O card inteiro é editado aqui e gravado de uma vez: a ordem da tela é a ordem das lutas.
export default function EditorCard({ evento, aoAlterar }) {
  const opcoes = useCarregar(async (signal) => {
    const [lutadores, cinturoes] = await Promise.all([
      listarTudo('/lutadores', signal), listarTudo('/cinturoes', signal),
    ])
    return { lutadores, cinturoes }
  })
  const proxima = useRef(0)
  const adicionar = useRef(null)
  const novaChave = () => { proxima.current += 1; return proxima.current }
  const [lutas, setLutas] = useState(() => evento.lutas.map((luta) => ({
    chave: novaChave(), tipo: luta.tipo, lutadores: luta.participantes.map((p) => p.id),
    cinturao: luta.cinturao?.id ?? '',
  })))
  const [erros, setErros] = useState({}) // { chave: { lutador_ids, times, cinturao_id } }
  const [erroGeral, setErroGeral] = useState(null)
  const [alterado, setAlterado] = useState(false)
  const [enviando, setEnviando] = useState(false)
  const [aviso, setAviso] = useState(null)
  useEffect(() => { aoAlterar?.(alterado) }, [alterado, aoAlterar])

  function mudar(novas, chave) {
    setLutas(novas)
    setAlterado(true)
    setErroGeral(null)
    if (chave) setErros((atuais) => ({ ...atuais, [chave]: undefined }))
  }
  const editar = (chave, mudancas) => mudar(lutas.map((l) => (l.chave === chave ? { ...l, ...mudancas } : l)), chave)

  const trocarTipo = (luta, tipo) => editar(luta.chave, { tipo, lutadores: vagas(tipo, luta.lutadores) })

  function mover(posicao, passo) {
    const novas = [...lutas]
    ;[novas[posicao], novas[posicao + passo]] = [novas[posicao + passo], novas[posicao]]
    mudar(novas)
  }

  async function salvar(e) {
    e.preventDefault()
    if (enviando) return
    const locais = Object.fromEntries(lutas.map((l) => [l.chave, problemaDa(l)]).filter(([, p]) => p))
    setErros(locais)
    setErroGeral(null)
    if (Object.keys(locais).length) return setErroGeral('Confira as lutas marcadas.')

    setEnviando(true)
    try {
      await api.put(`/eventos/${evento.id}/lutas`, { lutas: lutas.map(corpoDa) })
      setAlterado(false)
      setAviso('Card salvo.')
    } catch (erro) {
      // A API aponta a luta e o campo: "lutas.1.lutador_ids".
      const daApi = {}
      Object.entries(errosPorCampo(erro)).forEach(([caminho, mensagem]) => {
        const [, posicao, campo] = caminho.split('.')
        const luta = lutas[Number(posicao)]
        if (luta) daApi[luta.chave] = { ...daApi[luta.chave], [campo]: mensagem }
      })
      setErros(daApi)
      setErroGeral(Object.keys(daApi).length ? 'O card não foi salvo. Confira as lutas marcadas.' : mensagemDeErro(erro))
    } finally {
      setEnviando(false)
    }
  }

  // Quem está no card mas foi desativado continua na lista, identificado, até ser trocado.
  function escolhasDeLutador() {
    const ativos = opcoes.dados.lutadores.map((l) => ({ id: l.id, rotulo: l.nome_ringue }))
    const noCard = evento.lutas.flatMap((l) => l.participantes)
    const fora = noCard.filter((p) => !ativos.some((a) => a.id === p.id))
    return [...ativos, ...new Map(fora.map((p) => [p.id, { id: p.id, rotulo: `${p.nome_ringue} (inativo)` }])).values()]
  }

  function escolhasDeCinturao(luta) {
    // Qualquer cinturão vale em qualquer tipo de luta (RN-08).
    const ativos = opcoes.dados.cinturoes.map((c) => ({ id: c.id, rotulo: c.nome }))
    const antigo = evento.lutas.map((l) => l.cinturao).find((c) => c && c.id === luta.cinturao)
    if (antigo && !ativos.some((c) => c.id === antigo.id)) ativos.push({ id: antigo.id, rotulo: `${antigo.nome} (inativo)` })
    return ativos
  }

  const item = { sx: { minHeight: 44 } }

  return (
    <Stack component="section" aria-labelledby="card-titulo" spacing={2} sx={{ maxWidth: 560 }}>
      <Typography id="card-titulo" variant="h6" component="h2">Card de lutas</Typography>
      <EstadoRequisicao carregando={opcoes.carregando} erro={opcoes.erro}>
        {opcoes.dados && (
          <Stack component="form" onSubmit={salvar} noValidate spacing={2}>
            {lutas.length === 0 && <Typography color="text.secondary">Nenhuma luta no card.</Typography>}
            {lutas.map((luta, posicao) => {
              const erro = erros[luta.chave] ?? {}
              const numero = posicao + 1
              const erroElenco = erro.lutador_ids ?? erro.times
              return (
                <Paper key={luta.chave} component="fieldset" variant="outlined" sx={{ p: 2, m: 0, minWidth: 0 }}>
                  <Typography component="legend" sx={{ fontWeight: 700, px: 1 }}>Luta {numero}</Typography>
                  <Stack spacing={2}>
                    <Stack direction="row" spacing={1} justifyContent="flex-end">
                      <IconButton aria-label={`Subir a luta ${numero}`} disabled={posicao === 0}
                        onClick={() => mover(posicao, -1)}><ArrowUpward /></IconButton>
                      <IconButton aria-label={`Descer a luta ${numero}`} disabled={posicao === lutas.length - 1}
                        onClick={() => mover(posicao, 1)}><ArrowDownward /></IconButton>
                      <IconButton aria-label={`Remover a luta ${numero}`}
                        onClick={() => {
                          mudar(lutas.filter((l) => l.chave !== luta.chave))
                          setAviso(`Luta ${numero} removida.`)
                          setTimeout(() => adicionar.current?.focus())
                        }}><Delete /></IconButton>
                    </Stack>
                    <TextField select label="Tipo" value={luta.tipo} onChange={(e) => trocarTipo(luta, e.target.value)}>
                      {Object.entries(TIPO_LUTA_ROTULO).map(([v, r]) => <MenuItem key={v} value={v} {...item}>{r}</MenuItem>)}
                    </TextField>
                    {luta.lutadores.map((id, i) => (
                      // eslint-disable-next-line react/no-array-index-key
                      <TextField key={i} select label={rotuloDaVaga(luta.tipo, i)} value={id} error={Boolean(erroElenco)}
                        slotProps={{ select: { SelectDisplayProps: { 'aria-describedby': erroElenco ? `erro-${luta.chave}` : undefined } } }}
                        onChange={(e) => editar(luta.chave, {
                          lutadores: luta.lutadores.map((atual, j) => (j === i ? e.target.value : atual)),
                        })}>
                        {escolhasDeLutador().map((l) => <MenuItem key={l.id} value={l.id} {...item}>{l.rotulo}</MenuItem>)}
                      </TextField>
                    ))}
                    {erroElenco && <Alert id={`erro-${luta.chave}`} severity="error" role="alert">{erroElenco}</Alert>}
                    <TextField select label="Cinturão em jogo (opcional)" value={luta.cinturao}
                      error={Boolean(erro.cinturao_id)} helperText={erro.cinturao_id}
                      onChange={(e) => editar(luta.chave, { cinturao: e.target.value })}>
                      <MenuItem value="" {...item}>Nenhum</MenuItem>
                      {escolhasDeCinturao(luta).map((c) => <MenuItem key={c.id} value={c.id} {...item}>{c.rotulo}</MenuItem>)}
                    </TextField>
                  </Stack>
                </Paper>
              )
            })}
            <Button ref={adicionar} variant="outlined" startIcon={<Add />} disabled={lutas.length >= MAXIMO_DE_LUTAS}
              onClick={() => mudar([...lutas, { chave: novaChave(), tipo: 'simples', lutadores: vagas('simples'), cinturao: '' }])}>
              Adicionar luta
            </Button>
            {erroGeral && <Alert severity="error" role="alert">{erroGeral}</Alert>}
            {alterado && <Typography variant="body2" color="text.secondary">Há mudanças no card que ainda não foram salvas.</Typography>}
            <Button type="submit" variant="contained" size="large" disabled={enviando || !alterado}>
              {enviando ? 'Salvando…' : 'Salvar card'}
            </Button>
          </Stack>
        )}
      </EstadoRequisicao>
      <Snackbar open={Boolean(aviso)} autoHideDuration={4000} onClose={() => setAviso(null)} message={aviso} />
    </Stack>
  )
}
