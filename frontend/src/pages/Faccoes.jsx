import { Typography } from '@mui/material'
import CartaoTema from '../components/tema/CartaoTema'
import ListaPublica, { useFiltrosNaUrl } from '../components/tema/ListaPublica'

export default function Faccoes() {
  const filtros = useFiltrosNaUrl()
  return (
    <ListaPublica titulo="Facções" url="/faccoes" filtros={filtros} um="facção" varios="facções"
      vazio="Nenhuma facção por aqui."
      item={(faccao) => (
        <CartaoTema key={faccao.id} para={`/faccoes/${faccao.id}`} titulo={faccao.nome} imagem={faccao.logo_url}>
          <Typography variant="body2" color="text.secondary">
            {faccao.total_membros} {faccao.total_membros === 1 ? 'membro' : 'membros'}
          </Typography>
        </CartaoTema>
      )} />
  )
}
