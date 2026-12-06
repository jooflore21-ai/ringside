import { Box, Chip, Paper, Stack, Typography } from '@mui/material'
import ImagemProduto from '../components/ImagemProduto'
import PaginaDetalhe, { NomeComLink, ProdutosLigados, Secao } from '../components/tema/PaginaDetalhe'
import { ALINHAMENTO_ROTULO, TIPO_LUTA_ROTULO, descricaoDoReinado, formatarDia } from '../validacao/tema'

export default function DetalheLutador() {
  return (
    <PaginaDetalhe recurso="lutadores" voltar="Lutadores" naoEncontrado="Lutador não encontrado">
      {(lutador) => (
        <Stack spacing={3}>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
            <ImagemProduto produto={{ nome: lutador.nome_ringue, imagem_url: lutador.foto_url }}
              sx={{ width: { xs: '100%', sm: 240 }, height: 240, fontSize: '5rem' }} />
            <Box sx={{ minWidth: 0 }}>
              <Typography variant="h4" component="h1" sx={{ overflowWrap: 'break-word' }}>{lutador.nome_ringue}</Typography>
              <Chip variant="outlined" label={ALINHAMENTO_ROTULO[lutador.alinhamento]} sx={{ my: 1 }} />
              {lutador.faccao && (
                <Typography>Facção: <NomeComLink recurso="faccoes" registro={lutador.faccao} /></Typography>
              )}
              {lutador.bio && <Typography sx={{ mt: 1, whiteSpace: 'pre-line', overflowWrap: 'break-word' }}>{lutador.bio}</Typography>}
            </Box>
          </Stack>

          <Secao titulo="Títulos" vazio={lutador.titulos.length === 0} mensagemVazio="Ainda não conquistou títulos.">
            <ListaTitulos titulos={lutador.titulos} />
          </Secao>

          <Secao titulo="Lutas" vazio={lutador.lutas.length === 0} mensagemVazio="Nenhuma luta marcada.">
            <Stack component="ul" spacing={1} sx={{ listStyle: 'none', p: 0, m: 0 }}>
              {lutador.lutas.map((luta) => (
                <Paper component="li" key={`${luta.evento.id}-${luta.ordem}`} sx={{ px: 2, py: 1 }}>
                  <NomeComLink recurso="eventos" registro={luta.evento} />
                  <Typography variant="body2" color="text.secondary">
                    {formatarDia(luta.evento.data_hora)} · {TIPO_LUTA_ROTULO[luta.tipo]}
                    {luta.cinturao && ` · valendo ${luta.cinturao.nome}`}
                  </Typography>
                </Paper>
              ))}
            </Stack>
          </Secao>

          <ProdutosLigados titulo="Na loja" produtos={lutador.produtos} />
        </Stack>
      )}
    </PaginaDetalhe>
  )
}

export function ListaTitulos({ titulos }) {
  return (
    <Stack component="ul" spacing={1} sx={{ listStyle: 'none', p: 0, m: 0 }}>
      {titulos.map((titulo) => (
        <Paper component="li" key={`${titulo.cinturao.id}-${titulo.inicio}`} sx={{ px: 2, py: 1 }}>
          <NomeComLink recurso="cinturoes" registro={titulo.cinturao} />
          <Typography variant="body2" color="text.secondary">{descricaoDoReinado(titulo)}</Typography>
        </Paper>
      ))}
    </Stack>
  )
}
