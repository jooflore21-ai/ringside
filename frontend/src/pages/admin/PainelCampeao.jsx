import { useState } from 'react'
import { Alert, Box, Button, MenuItem, Paper, Snackbar, Stack, TextField, Typography } from '@mui/material'
import { api, errosPorCampo } from '../../api/cliente'
import { listarTudo } from '../../api/listarTudo'
import DialogoConfirmacao from '../../components/DialogoConfirmacao'
import EstadoRequisicao from '../../components/EstadoRequisicao'
import { useCarregar } from '../../hooks/useCarregar'
import { deCampoDataHora, descricaoDoReinado, nomesDosCampeoes } from '../../validacao/tema'

const MODOS = {
  campeao: { rotulo: 'Campeão', caminho: 'campeao', aviso: 'Novo campeão coroado.' },
  interino: { rotulo: 'Campeão interino', caminho: 'interino', aviso: 'Campeão interino coroado.' },
}

// Quem pode ser coroado agora: sem campeão não há interino; com interino em aberto,
// é preciso unificar ou encerrar o interinato antes de coroar outro campeão (RN-19, RN-21).
function modosPossiveis(atual, interino) {
  if (interino) return ['interino']
  return atual ? ['campeao', 'interino'] : ['campeao']
}

// Campeão, interino, unificação e vacância de um cinturão. O histórico não se edita (RN-11),
// por isso toda ação pede confirmação.
export default function PainelCampeao({ cinturao: inicial }) {
  const [cinturao, setCinturao] = useState(inicial)
  const duplas = cinturao.divisao === 'duplas'
  const candidatos = useCarregar(
    (signal) => listarTudo(duplas ? '/faccoes' : '/lutadores', signal), [duplas],
  )
  const [modoPedido, setModoPedido] = useState('campeao')
  const [escolhido, setEscolhido] = useState('')
  const [inicio, setInicio] = useState('')
  const [erros, setErros] = useState({})
  const [confirmando, setConfirmando] = useState(null) // 'coroar' | 'vagar' | 'campeaoVenceu' | 'interinoVenceu' | 'encerrar'
  const [aviso, setAviso] = useState(null)

  const campoDaApi = duplas ? 'faccao_id' : 'lutador_id'
  const opcoes = candidatos.dados ?? []
  const nomeDe = (opcao) => opcao?.nome_ringue ?? opcao?.nome
  const nomeEscolhido = nomeDe(opcoes.find((o) => o.id === escolhido))
  const atual = cinturao.campeao_atual
  const interino = cinturao.campeao_interino
  const modos = modosPossiveis(atual, interino)
  const modo = modos.includes(modoPedido) ? modoPedido : modos[0]

  function pedirCoroacao(evento) {
    evento.preventDefault()
    if (!escolhido) return setErros({ [campoDaApi]: duplas ? 'Escolha a facção.' : 'Escolha o lutador.' })
    setErros({})
    setConfirmando('coroar')
  }

  // Toda ação devolve o cinturão atualizado.
  async function agir(caminho, corpo, mensagem) {
    const { data } = await api.post(`/cinturoes/${cinturao.id}/${caminho}`, corpo)
    setCinturao(data)
    setConfirmando(null)
    setAviso(mensagem)
  }

  async function coroar() {
    try {
      await agir(MODOS[modo].caminho, {
        [campoDaApi]: escolhido, inicio: inicio ? deCampoDataHora(inicio) : null,
      }, MODOS[modo].aviso)
      setEscolhido('')
      setInicio('')
    } catch (e) {
      const daApi = errosPorCampo(e)
      if (!daApi[campoDaApi] && !daApi.inicio) throw e // o diálogo mostra o erro geral
      setErros(daApi) // o erro de um campo aparece no próprio campo
      setConfirmando(null)
    }
  }

  const confirmacoes = {
    coroar: {
      titulo: modo === 'interino' ? 'Coroar campeão interino?' : 'Coroar campeão?',
      rotulo: 'Coroar',
      texto: modo === 'interino'
        ? `"${nomeEscolhido}" passa a ser o campeão interino. O reinado do campeão continua${interino ? ' e o interinato atual é encerrado' : ''}.`
        : `"${nomeEscolhido}" passa a ser o campeão. O reinado atual, se houver, é encerrado e o histórico não pode ser editado.`,
      acao: coroar,
    },
    campeaoVenceu: {
      titulo: 'O campeão venceu a unificação?', rotulo: 'Confirmar',
      texto: `${nomesDosCampeoes(atual)} segue como campeão indiscutível e o interinato é encerrado.`,
      acao: () => agir('unificar', { vencedor: 'campeao' }, 'Título unificado.'),
    },
    interinoVenceu: {
      titulo: 'O interino venceu a unificação?', rotulo: 'Confirmar',
      texto: `${nomesDosCampeoes(interino)} passa a campeão indiscutível e o reinado de ${nomesDosCampeoes(atual)} é encerrado.`,
      acao: () => agir('unificar', { vencedor: 'interino' }, 'Título unificado.'),
    },
    encerrar: {
      titulo: 'Encerrar o interinato?', rotulo: 'Encerrar',
      texto: 'O reinado interino termina agora e o campeão continua.',
      acao: () => agir('interino/encerrar', undefined, 'Interinato encerrado.'),
    },
    vagar: {
      titulo: 'O campeão deixa o título?', rotulo: 'Vagar',
      texto: interino
        ? `O reinado de ${nomesDosCampeoes(atual)} é encerrado e ${nomesDosCampeoes(interino)} assume como campeão indiscutível.`
        : 'O reinado atual é encerrado agora e o cinturão fica sem campeão.',
      acao: () => agir('vagar', undefined, interino ? 'O interino assumiu o título.' : 'Título vago.'),
    },
  }
  const confirmacao = confirmacoes[confirmando]

  return (
    <Paper component="section" aria-labelledby="campeao-titulo" sx={{ p: 2, maxWidth: 560 }}>
      <Typography id="campeao-titulo" variant="h6" component="h2">Campeão atual</Typography>
      <Detentor reinado={atual} />

      {interino && (
        <>
          <Typography variant="h6" component="h3">Campeão interino</Typography>
          <Detentor reinado={interino} />
          <Stack spacing={1} sx={{ mb: 2 }}>
            <Button variant="outlined" onClick={() => setConfirmando('campeaoVenceu')}>Campeão venceu a unificação</Button>
            <Button variant="outlined" onClick={() => setConfirmando('interinoVenceu')}>Interino venceu a unificação</Button>
            <Button onClick={() => setConfirmando('encerrar')}>Encerrar interinato</Button>
          </Stack>
        </>
      )}

      {!cinturao.ativo ? (
        <Alert severity="info" sx={{ mb: 2 }}>Reative o cinturão para coroar um campeão.</Alert>
      ) : (
        <EstadoRequisicao carregando={candidatos.carregando} erro={candidatos.erro}>
          <Stack component="form" onSubmit={pedirCoroacao} noValidate spacing={2}>
            {modos.length > 1 && (
              <TextField select label="Coroar como" value={modo} id="modo"
                onChange={(e) => { setModoPedido(e.target.value); setErros({}) }}>
                {modos.map((m) => <MenuItem key={m} value={m} sx={{ minHeight: 44 }}>{MODOS[m].rotulo}</MenuItem>)}
              </TextField>
            )}
            <TextField select value={escolhido} id={campoDaApi}
              label={`${duplas ? 'Facção' : 'Lutador'}: novo ${MODOS[modo].rotulo.toLowerCase()}`}
              onChange={(e) => { setEscolhido(e.target.value); setErros({}) }}
              error={Boolean(erros[campoDaApi])} helperText={erros[campoDaApi]}>
              {opcoes.map((o) => <MenuItem key={o.id} value={o.id} sx={{ minHeight: 44 }}>{nomeDe(o)}</MenuItem>)}
            </TextField>
            <TextField type="datetime-local" label="Início (opcional, Brasília)" value={inicio} id="inicio"
              onChange={(e) => { setInicio(e.target.value); setErros({}) }}
              error={Boolean(erros.inicio)} helperText={erros.inicio ?? 'Em branco: agora.'}
              slotProps={{ inputLabel: { shrink: true } }} />
            <Button type="submit" variant="contained" size="large">Coroar</Button>
          </Stack>
        </EstadoRequisicao>
      )}
      {atual && <Button sx={{ mt: 1 }} onClick={() => setConfirmando('vagar')}>O campeão deixa o título</Button>}

      <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
        {cinturao.reinados.length} {cinturao.reinados.length === 1 ? 'reinado' : 'reinados'} no histórico.
      </Typography>

      {confirmacao && (
        <DialogoConfirmacao titulo={confirmacao.titulo} rotuloConfirmar={confirmacao.rotulo}
          texto={confirmacao.texto} aoConfirmar={confirmacao.acao} aoCancelar={() => setConfirmando(null)} />
      )}
      <Snackbar open={Boolean(aviso)} autoHideDuration={4000} onClose={() => setAviso(null)} message={aviso} />
    </Paper>
  )
}

function Detentor({ reinado }) {
  return (
    <Box sx={{ mb: 2 }}>
      <Typography sx={{ overflowWrap: 'break-word' }}>{nomesDosCampeoes(reinado)}</Typography>
      {reinado && <Typography variant="body2" color="text.secondary">{descricaoDoReinado(reinado)}</Typography>}
    </Box>
  )
}
