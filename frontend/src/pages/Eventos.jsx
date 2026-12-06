import { Tab, Tabs, Typography } from '@mui/material'
import CartaoTema from '../components/tema/CartaoTema'
import ListaPublica, { useFiltrosNaUrl } from '../components/tema/ListaPublica'
import { formatarDataHora } from '../validacao/tema'

export default function Eventos() {
  const filtros = useFiltrosNaUrl()
  const quando = filtros.params.get('quando') === 'passados' ? 'passados' : 'proximos'

  return (
    <ListaPublica titulo="Eventos" url="/eventos" filtros={filtros} consulta={{ quando }}
      um="evento" varios="eventos" semLimpar
      painel={{ id: 'painel', role: 'tabpanel', 'aria-labelledby': `aba-${quando}` }}
      vazio={quando === 'passados' ? 'Nenhum evento passado.' : 'Nenhum evento marcado.'}
      controles={
        <Tabs value={quando} variant="fullWidth" aria-label="Período dos eventos"
          onChange={(_, valor) => filtros.alterar({ quando: valor === 'passados' ? valor : '' })}>
          <Tab value="proximos" label="Próximos" id="aba-proximos" aria-controls="painel" />
          <Tab value="passados" label="Passados" id="aba-passados" aria-controls="painel" />
        </Tabs>
      }
      item={(evento) => (
        <CartaoTema key={evento.id} para={`/eventos/${evento.id}`} titulo={evento.nome}>
          <Typography variant="body2">{formatarDataHora(evento.data_hora)}</Typography>
          <Typography variant="body2" color="text.secondary">{evento.local}</Typography>
        </CartaoTema>
      )} />
  )
}
