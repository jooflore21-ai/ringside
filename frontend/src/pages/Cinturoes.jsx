import { Typography } from '@mui/material'
import CartaoTema from '../components/tema/CartaoTema'
import ListaPublica, { useFiltrosNaUrl } from '../components/tema/ListaPublica'
import { DIVISAO_ROTULO, nomesDosCampeoes } from '../validacao/tema'

export default function Cinturoes() {
  const filtros = useFiltrosNaUrl()
  return (
    <ListaPublica titulo="Cinturões" url="/cinturoes" filtros={filtros} um="cinturão" varios="cinturões"
      vazio="Nenhum cinturão por aqui."
      item={(cinturao) => (
        <CartaoTema key={cinturao.id} para={`/cinturoes/${cinturao.id}`} titulo={cinturao.nome}
          imagem={cinturao.imagem_url}>
          <Typography variant="body2" color="text.secondary">{DIVISAO_ROTULO[cinturao.divisao]}</Typography>
          <Typography variant="body2" sx={{ overflowWrap: 'break-word' }}>{nomesDosCampeoes(cinturao.campeao_atual)}</Typography>
          {cinturao.campeao_interino && (
            <Typography variant="body2" sx={{ overflowWrap: 'break-word' }}>
              Interino: {nomesDosCampeoes(cinturao.campeao_interino)}
            </Typography>
          )}
        </CartaoTema>
      )} />
  )
}
