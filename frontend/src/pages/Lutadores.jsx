import { useCallback, useEffect, useState } from 'react'
import { Chip, MenuItem, Stack, TextField, Typography } from '@mui/material'
import { listarTudo } from '../api/listarTudo'
import CartaoTema from '../components/tema/CartaoTema'
import ListaPublica, { useFiltrosNaUrl } from '../components/tema/ListaPublica'
import { useCarregar } from '../hooks/useCarregar'
import { ALINHAMENTO_ROTULO } from '../validacao/tema'

const ESPERA_DIGITACAO = 400

export default function Lutadores() {
  const filtros = useFiltrosNaUrl()
  const { params, alterar } = filtros
  const busca = params.get('busca') ?? ''
  const alinhamento = params.get('alinhamento') ?? ''
  const faccao = params.get('faccao') ?? ''
  const faccoes = useCarregar((signal) => listarTudo('/faccoes', signal))

  return (
    <ListaPublica titulo="Lutadores" url="/lutadores" filtros={filtros}
      consulta={{ busca: busca || undefined, alinhamento: alinhamento || undefined, faccao: faccao || undefined }}
      um="lutador" varios="lutadores" vazio="Nenhum lutador encontrado."
      controles={<Filtros busca={busca} alinhamento={alinhamento} faccao={faccao}
        faccoes={faccoes.dados ?? []} alterar={alterar} />}
      item={(lutador) => (
        <CartaoTema key={lutador.id} para={`/lutadores/${lutador.id}`} titulo={lutador.nome_ringue}
          imagem={lutador.foto_url}>
          {lutador.faccao && <Typography variant="body2" color="text.secondary">{lutador.faccao.nome}</Typography>}
          <Chip size="small" variant="outlined" label={ALINHAMENTO_ROTULO[lutador.alinhamento]} sx={{ mt: 0.5 }} />
        </CartaoTema>
      )} />
  )
}

function Filtros({ busca, alinhamento, faccao, faccoes, alterar }) {
  const [texto, setTexto] = useState(busca)
  const aoMudarBusca = useCallback((valor) => alterar({ busca: valor }), [alterar])

  // A busca só vai para a URL 400 ms depois da última tecla.
  useEffect(() => {
    if (texto.trim() === busca) return undefined
    const espera = setTimeout(() => aoMudarBusca(texto.trim()), ESPERA_DIGITACAO)
    return () => clearTimeout(espera)
  }, [texto, busca, aoMudarBusca])

  useEffect(() => {
    setTexto((atual) => (atual.trim() === busca ? atual : busca))
  }, [busca])

  const opcao = { sx: { minHeight: 44 } }

  return (
    <Stack component="form" role="search" aria-label="Buscar lutadores" onSubmit={(e) => e.preventDefault()}
      direction={{ xs: 'column', md: 'row' }} spacing={2}>
      <TextField type="search" label="Buscar lutador" value={texto} onChange={(e) => setTexto(e.target.value)}
        fullWidth autoComplete="off" slotProps={{ htmlInput: { maxLength: 100, enterKeyHint: 'search' } }} />
      <TextField select label="Alinhamento" value={alinhamento} fullWidth sx={{ maxWidth: { md: 220 } }}
        onChange={(e) => alterar({ alinhamento: e.target.value })}>
        <MenuItem value="" {...opcao}>Todos</MenuItem>
        {Object.entries(ALINHAMENTO_ROTULO).map(([v, rotulo]) => <MenuItem key={v} value={v} {...opcao}>{rotulo}</MenuItem>)}
      </TextField>
      <TextField select label="Facção" value={faccoes.some((f) => String(f.id) === faccao) ? faccao : ''} fullWidth
        sx={{ maxWidth: { md: 240 } }} onChange={(e) => alterar({ faccao: e.target.value })}>
        <MenuItem value="" {...opcao}>Todas</MenuItem>
        {faccoes.map((f) => <MenuItem key={f.id} value={String(f.id)} {...opcao}>{f.nome}</MenuItem>)}
      </TextField>
    </Stack>
  )
}
