import { startTransition } from 'react'
import { useNavegacaoAcessivel } from '../hooks/useNavegacaoAcessivel'
import { AppBar, Badge, Box, Container, IconButton, Toolbar, Typography, Button } from '@mui/material'
import ShoppingCartOutlined from '@mui/icons-material/ShoppingCartOutlined'
import { Link as RouterLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { useCarrinho } from '../contexts/CarrinhoContext'
import MenuConta from './MenuConta'
import MenuTema from './MenuTema'

export default function Layout() {
  const { usuario, logado, ehAdmin, verificando, sair } = useAuth()
  const { quantidadeTotal } = useCarrinho()
  const local = useLocation()
  const navigate = useNavigate()
  const conteudo = useNavegacaoAcessivel()

  // Quem clica em "Entrar" volta para a página onde estava.
  const jaNoAcesso = ['/login', '/cadastro'].includes(local.pathname)
  const estadoEntrar = jaNoAcesso ? local.state : { de: local.pathname + local.search }

  function aoSair() {
    // As duas mudanças juntas: sem isso, uma página protegida mandaria para o login.
    startTransition(() => {
      sair()
      navigate('/')
    })
  }

  return (
    <>
      <Box component="a" href="#conteudo"
        onClick={(e) => { e.preventDefault(); conteudo.current.focus() }}
        sx={{ position: 'absolute', left: 8, top: -100, zIndex: 'tooltip', minHeight: 44, px: 2,
          display: 'inline-flex', alignItems: 'center', bgcolor: 'background.paper', color: 'primary.light',
          '&:focus': { top: 8 } }}>
        Pular para o conteúdo
      </Box>
      <AppBar position="sticky" color="default" component="header">
        <Toolbar component="nav" aria-label="Navegação principal" sx={{ gap: 1 }}>
          <MenuTema />
          <Box sx={{ flexGrow: { xs: 1, md: 0 }, mr: { md: 2 } }}>
            <Typography component={RouterLink} to="/" variant="h6"
              sx={{ display: 'inline-flex', alignItems: 'center', minHeight: 44, color: 'primary.light',
                textDecoration: 'none', fontWeight: 800 }}>
              RINGSIDE
            </Typography>
          </Box>
          {/* Em "md" o menu do tema (order 1) ocupa o meio; a conta e o carrinho vêm depois. */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, order: 2, minWidth: 0 }}>
          {logado && <MenuConta nome={usuario.nome} ehAdmin={ehAdmin} aoSair={aoSair} />}
          {!logado && !verificando && (
            <Button component={RouterLink} to="/login" state={estadoEntrar}>Entrar</Button>
          )}
          <IconButton component={RouterLink} to="/carrinho" aria-label={`Carrinho com ${quantidadeTotal} ${quantidadeTotal === 1 ? 'item' : 'itens'}`}>
            <Badge badgeContent={quantidadeTotal} color="primary"><ShoppingCartOutlined /></Badge>
          </IconButton>
          </Box>
        </Toolbar>
      </AppBar>
      <Box component="main" id="conteudo" ref={conteudo} tabIndex={-1}>
        <Container sx={{ py: 3 }}>
          <Outlet />
        </Container>
      </Box>
    </>
  )
}
