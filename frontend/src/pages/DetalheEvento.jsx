import { Fragment } from 'react'
import { Box, Paper, Stack, Typography } from '@mui/material'
import PaginaDetalhe, { NomeComLink, ProdutosLigados, Secao } from '../components/tema/PaginaDetalhe'
import { TIPO_LUTA_ROTULO, formatarDataHora } from '../validacao/tema'

export default function DetalheEvento() {
  return (
    <PaginaDetalhe recurso="eventos" voltar="Eventos" naoEncontrado="Evento não encontrado">
      {(evento) => (
        <Stack spacing={3}>
          <Box>
            <Typography variant="h4" component="h1" sx={{ overflowWrap: 'break-word' }}>{evento.nome}</Typography>
            <Typography>{formatarDataHora(evento.data_hora)} (horário de Brasília)</Typography>
            <Typography color="text.secondary">{evento.local}</Typography>
            {evento.descricao && <Typography sx={{ mt: 1, whiteSpace: 'pre-line', overflowWrap: 'break-word' }}>{evento.descricao}</Typography>}
          </Box>

          <Secao titulo="Card de lutas" vazio={evento.lutas.length === 0} mensagemVazio="O card ainda não foi anunciado.">
            <Stack component="ol" spacing={1.5} sx={{ listStyle: 'none', p: 0, m: 0 }}>
              {evento.lutas.map((luta) => (
                <Paper component="li" key={luta.ordem} sx={{ p: 2 }}>
                  <Typography variant="subtitle2" component="h3" color="text.secondary">
                    Luta {luta.ordem} · {TIPO_LUTA_ROTULO[luta.tipo]}
                  </Typography>
                  <Elenco luta={luta} />
                  {luta.cinturao && (
                    <Typography variant="body2">Valendo: <NomeComLink recurso="cinturoes" registro={luta.cinturao} /></Typography>
                  )}
                </Paper>
              ))}
            </Stack>
          </Secao>

          <ProdutosLigados titulo="Ingressos e produtos do evento" produtos={evento.ingressos} />
        </Stack>
      )}
    </PaginaDetalhe>
  )
}

// Cada lado da luta: em duplas, um time; nas demais, um lutador.
const lados = ({ tipo, participantes }) => (
  tipo === 'duplas'
    ? [1, 2].map((time) => participantes.filter((p) => p.time === time))
    : participantes.map((p) => [p])
)

function Elenco({ luta }) {
  const sinal = (texto) => <Typography component="span" color="text.secondary">{texto}</Typography>
  return (
    <Stack direction="row" columnGap={1} flexWrap="wrap" useFlexGap alignItems="center">
      {lados(luta).map((lado, i) => (
        <Fragment key={lado.map((p) => p.id).join('-')}>
          {i > 0 && sinal('×')}
          {lado.map((lutador, j) => (
            <Fragment key={lutador.id}>
              {j > 0 && sinal('e')}
              <NomeComLink recurso="lutadores" registro={lutador} />
            </Fragment>
          ))}
        </Fragment>
      ))}
    </Stack>
  )
}
