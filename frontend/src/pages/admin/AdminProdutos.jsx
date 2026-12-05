import { useEffect, useState } from 'react'
import {
  Alert, Avatar, Box, Button, Paper, Snackbar, Stack, Table, TableBody, TableCell, TableContainer, TableHead,
  TableRow, Typography,
} from '@mui/material'
import Add from '@mui/icons-material/Add'
import { Link as RouterLink, useLocation, useNavigate } from 'react-router-dom'
import { api, mensagemDeErro } from '../../api/cliente'
import CabecalhoAdmin from '../../components/CabecalhoAdmin'
import DialogoConfirmacao from '../../components/DialogoConfirmacao'
import EstadoRequisicao from '../../components/EstadoRequisicao'
import Paginacao from '../../components/Paginacao'
import SeloStatus from '../../components/SeloStatus'
import { useCarregar } from '../../hooks/useCarregar'
import { formatarPreco, paraPrecoApi } from '../../validacao/catalogo'

const POR_PAGINA = 10

function Miniatura({ produto }) {
  return (
    <Avatar variant="rounded" src={produto.imagem_url ?? undefined} alt={`Imagem de ${produto.nome}`}
      sx={{ width: 56, height: 56 }}>
      {produto.nome.slice(0, 1).toUpperCase()}
    </Avatar>
  )
}

export default function AdminProdutos() {
  const local = useLocation()
  const navigate = useNavigate()
  const [pagina, setPagina] = useState(1)
  const { dados, carregando, erro, recarregar } = useCarregar(
    (signal) => api.get('/admin/produtos', { params: { pagina, tamanho: POR_PAGINA }, signal }).then((r) => r.data),
    [pagina],
  )
  const [desativando, setDesativando] = useState(null)
  const [aviso, setAviso] = useState(local.state?.aviso ?? null)
  const [erroAcao, setErroAcao] = useState(null)

  // O aviso veio da tela de edição; limpa o estado para não reaparecer ao recarregar a página.
  useEffect(() => {
    if (local.state?.aviso) navigate(local.pathname, { replace: true, state: null })
  }, [local.pathname, local.state, navigate])

  async function desativar() {
    await api.delete(`/produtos/${desativando.id}`)
    setAviso('Produto desativado.')
    setDesativando(null)
    recarregar()
  }

  async function reativar(produto) {
    setErroAcao(null)
    try {
      await api.put(`/produtos/${produto.id}`, {
        nome: produto.nome,
        descricao: produto.descricao,
        preco: paraPrecoApi(produto.preco),
        estoque: produto.estoque,
        estoque_lido: produto.estoque,
        categoria_id: produto.categoria.id,
        imagem_url: produto.imagem_url,
        ativo: true,
      })
      setAviso('Produto reativado.')
      recarregar()
    } catch (e) {
      setErroAcao(mensagemDeErro(e))
      if (e.response?.status === 409) recarregar()
    }
  }

  const botoes = (produto) => (
    <Stack direction="row" spacing={1}>
      <Button component={RouterLink} to={`/admin/produtos/${produto.id}`}
        aria-label={`Editar ${produto.nome}`}>Editar</Button>
      {produto.ativo
        ? <Button color="inherit" onClick={() => setDesativando(produto)}
          aria-label={`Desativar ${produto.nome}`}>Desativar</Button>
        : <Button onClick={() => reativar(produto)} aria-label={`Reativar ${produto.nome}`}>Reativar</Button>}
    </Stack>
  )

  const itens = dados?.itens ?? []

  return (
    <>
      <CabecalhoAdmin titulo="Produtos"
        acao={<Button variant="contained" startIcon={<Add />} component={RouterLink} to="/admin/produtos/novo">
          Novo produto</Button>} />
      {erroAcao && <Alert severity="error" role="alert" onClose={() => setErroAcao(null)} sx={{ mb: 2 }}>{erroAcao}</Alert>}

      <EstadoRequisicao carregando={carregando && !dados} erro={erro} vazio={!erro && dados && dados.total === 0}
        mensagemVazio="Nenhum produto ainda. Cadastre o primeiro.">
        {/* Celular: um cartão por produto. */}
        <Stack component="ul" spacing={1.5} sx={{ listStyle: 'none', p: 0, m: 0, display: { xs: 'flex', md: 'none' } }}>
          {itens.map((produto) => (
            <Paper key={produto.id} component="li" sx={{ p: 2 }}>
              <Stack direction="row" spacing={2} alignItems="flex-start">
                <Miniatura produto={produto} />
                <Box sx={{ minWidth: 0, flexGrow: 1 }}>
                  <Typography variant="subtitle1" sx={{ fontWeight: 700, overflowWrap: 'break-word' }}>
                    {produto.nome}
                  </Typography>
                  <Typography color="text.secondary" variant="body2">{produto.categoria.nome}</Typography>
                  <Typography>{formatarPreco(produto.preco)} · {produto.estoque} un.</Typography>
                  <Box sx={{ mt: 0.5 }}><SeloStatus ativo={produto.ativo} /></Box>
                </Box>
              </Stack>
              <Box sx={{ mt: 1 }}>{botoes(produto)}</Box>
            </Paper>
          ))}
        </Stack>

        {/* A partir de "md": tabela. */}
        <TableContainer component={Paper} sx={{ display: { xs: 'none', md: 'block' } }}>
          <Table aria-label="Produtos">
            <TableHead>
              <TableRow>
                <TableCell>Produto</TableCell>
                <TableCell>Categoria</TableCell>
                <TableCell align="right">Preço</TableCell>
                <TableCell align="right">Estoque</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {itens.map((produto) => (
                <TableRow key={produto.id}>
                  <TableCell>
                    <Stack direction="row" spacing={2} alignItems="center">
                      <Miniatura produto={produto} />
                      <Typography sx={{ overflowWrap: 'break-word' }}>{produto.nome}</Typography>
                    </Stack>
                  </TableCell>
                  <TableCell>{produto.categoria.nome}</TableCell>
                  <TableCell align="right">{formatarPreco(produto.preco)}</TableCell>
                  <TableCell align="right">{produto.estoque}</TableCell>
                  <TableCell><SeloStatus ativo={produto.ativo} /></TableCell>
                  <TableCell>{botoes(produto)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
        {dados && <Paginacao pagina={pagina} total={dados.total} tamanho={POR_PAGINA} aoMudar={setPagina} />}
      </EstadoRequisicao>
      {erro && <Button sx={{ mt: 2 }} variant="contained" onClick={recarregar}>Tentar de novo</Button>}

      {desativando && (
        <DialogoConfirmacao titulo="Desativar produto?" rotuloConfirmar="Desativar"
          texto={`"${desativando.nome}" deixa de aparecer na loja. Você pode reativá-lo depois.`}
          aoConfirmar={desativar} aoCancelar={() => setDesativando(null)} />
      )}
      <Snackbar open={Boolean(aviso)} autoHideDuration={4000} onClose={() => setAviso(null)} message={aviso} />
    </>
  )
}
