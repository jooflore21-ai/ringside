import { Box, Paper, Stack, Typography } from '@mui/material'
import ImagemProduto from '../components/ImagemProduto'
import PaginaDetalhe, { NomeComLink, ProdutosLigados, Secao } from '../components/tema/PaginaDetalhe'
import { DIVISAO_ROTULO, descricaoDoReinado } from '../validacao/tema'

export default function DetalheCinturao() {
  return (
    <PaginaDetalhe recurso="cinturoes" voltar="Cinturões" naoEncontrado="Cinturão não encontrado">
      {(cinturao) => (
        <Stack spacing={3}>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
            <ImagemProduto produto={{ nome: cinturao.nome, imagem_url: cinturao.imagem_url }}
              sx={{ width: { xs: '100%', sm: 240 }, height: 200, fontSize: '5rem' }} />
            <Box sx={{ minWidth: 0 }}>
              <Typography variant="h4" component="h1" sx={{ overflowWrap: 'break-word' }}>{cinturao.nome}</Typography>
              <Typography color="text.secondary">Divisão: {DIVISAO_ROTULO[cinturao.divisao]}</Typography>
              {cinturao.descricao && <Typography sx={{ mt: 1, whiteSpace: 'pre-line', overflowWrap: 'break-word' }}>{cinturao.descricao}</Typography>}
            </Box>
          </Stack>

          <Secao titulo="Campeão atual" vazio={!cinturao.campeao_atual} mensagemVazio="Título vago.">
            {cinturao.campeao_atual && <Reinado reinado={cinturao.campeao_atual} />}
          </Secao>

          {cinturao.campeao_interino && (
            <Secao titulo="Campeão interino">
              <Reinado reinado={cinturao.campeao_interino} />
            </Secao>
          )}

          <Secao titulo="Histórico de reinados" vazio={cinturao.reinados.length === 0}
            mensagemVazio="Nenhum campeão até hoje.">
            <Stack component="ol" spacing={1} sx={{ listStyle: 'none', p: 0, m: 0 }}>
              {cinturao.reinados.map((reinado) => <li key={reinado.id}><Reinado reinado={reinado} /></li>)}
            </Stack>
          </Secao>

          <ProdutosLigados titulo="Réplicas e produtos" produtos={cinturao.produtos} />
        </Stack>
      )}
    </PaginaDetalhe>
  )
}

function Reinado({ reinado }) {
  return (
    <Paper sx={{ px: 2, py: 1 }}>
      {reinado.faccao && <Box><NomeComLink recurso="faccoes" registro={reinado.faccao} /></Box>}
      <Stack direction="row" spacing={2} useFlexGap flexWrap="wrap">
        {reinado.campeoes.map((lutador) => <NomeComLink key={lutador.id} recurso="lutadores" registro={lutador} />)}
      </Stack>
      <Typography variant="body2" color="text.secondary">{descricaoDoReinado(reinado)}</Typography>
    </Paper>
  )
}
