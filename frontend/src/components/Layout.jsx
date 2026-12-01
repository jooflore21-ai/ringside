import { startTransition } from 'react'
import { AppBar, Badge, Box, Container, IconButton, Toolbar, Typography, Button } from '@mui/material'
import ShoppingCartOutlined from '@mui/icons-material/ShoppingCartOutlined'
import { Link as RouterLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { useCarrinho } from '../contexts/CarrinhoContext'
import MenuConta from './MenuConta'

export default function Layout() {
  const { usuario, logado, ehAdmin, verificando, sair } = useAuth()
  const { quantidadeTotal } = useCarrinho()
  const local = useLocation()
  const navigate = useNavigate()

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
      <AppBar position="sticky" color="default" component="header">
        <Toolbar component="nav" aria-label="Navegação principal" sx={{ gap: 1 }}>
          <Box sx={{ flexGrow: 1 }}>
            <Typography component={RouterLink} to="/" variant="h6"
              sx={{ display: 'inline-flex', alignItems: 'center', minHeight: 44, color: 'primary.light',
                textDecoration: 'none', fontWeight: 800 }}>
              RINGSIDE
            </Typography>
          </Box>
          {logado && <MenuConta nome={usuario.nome} ehAdmin={ehAdmin} aoSair={aoSair} />}
          {!logado && !verificando && (
            <Button component={RouterLink} to="/login" state={estadoEntrar}>Entrar</Button>
          )}
          <IconButton component={RouterLink} to="/carrinho" aria-label={`Carrinho com ${quantidadeTotal} itens`}>
            <Badge badgeContent={quantidadeTotal} color="primary"><ShoppingCartOutlined /></Badge>
          </IconButton>
        </Toolbar>
      </AppBar>
      <Box component="main">
        <Container sx={{ py: 3 }}>
          <Outlet />
        </Container>
      </Box>
    </>
  )
}
