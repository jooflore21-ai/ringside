import { Box, Paper, Stack, Typography } from '@mui/material'
import ImagemProduto from '../components/ImagemProduto'
import PaginaDetalhe, { NomeComLink, ProdutosLigados, Secao } from '../components/tema/PaginaDetalhe'
import { ListaTitulos } from './DetalheLutador'

export default function DetalheFaccao() {
  return (
    <PaginaDetalhe recurso="faccoes" voltar="Facções" naoEncontrado="Facção não encontrada">
      {(faccao) => (
        <Stack spacing={3}>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
            <ImagemProduto produto={{ nome: faccao.nome, imagem_url: faccao.logo_url }}
              sx={{ width: { xs: '100%', sm: 200 }, height: 200, fontSize: '5rem' }} />
            <Box sx={{ minWidth: 0 }}>
              <Typography variant="h4" component="h1" sx={{ overflowWrap: 'break-word' }}>{faccao.nome}</Typography>
              {faccao.descricao && <Typography sx={{ mt: 1, whiteSpace: 'pre-line', overflowWrap: 'break-word' }}>{faccao.descricao}</Typography>}
            </Box>
          </Stack>

          <Secao titulo="Membros" vazio={faccao.membros.length === 0} mensagemVazio="Sem membros no momento.">
            <Stack component="ul" spacing={1} sx={{ listStyle: 'none', p: 0, m: 0 }}>
              {faccao.membros.map((membro) => (
                <Paper component="li" key={membro.id} sx={{ px: 2, py: 0.5, minHeight: 44, display: 'flex', alignItems: 'center' }}>
                  <NomeComLink recurso="lutadores" registro={membro} />
                </Paper>
              ))}
            </Stack>
          </Secao>

          <Secao titulo="Títulos" vazio={faccao.titulos.length === 0} mensagemVazio="Ainda não conquistou títulos.">
            <ListaTitulos titulos={faccao.titulos} />
          </Secao>

          <ProdutosLigados titulo="Na loja" produtos={faccao.produtos} />
        </Stack>
      )}
    </PaginaDetalhe>
  )
}
