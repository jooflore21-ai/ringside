import { useState } from 'react'
import { Box, Button, Divider, IconButton, ListSubheader, Menu, MenuItem, Typography } from '@mui/material'
import AccountCircle from '@mui/icons-material/AccountCircle'
import { Link as RouterLink } from 'react-router-dom'

// Mobile first: no celular, a conta cabe em um ícone que abre um menu.
// A partir de "sm" há espaço, e as mesmas opções ficam na barra.
export default function MenuConta({ nome, ehAdmin, aoSair }) {
  const [ancora, setAncora] = useState(null)
  const fechar = () => setAncora(null)

  return (
    <>
      <Box sx={{ display: { xs: 'block', sm: 'none' } }}>
        <IconButton aria-label={`Menu da conta de ${nome}`} aria-haspopup="menu"
          aria-expanded={Boolean(ancora)} onClick={(e) => setAncora(e.currentTarget)}>
          <AccountCircle />
        </IconButton>
        <Menu anchorEl={ancora} open={Boolean(ancora)} onClose={fechar}>
          <ListSubheader sx={{ maxWidth: 260, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
            {nome}
          </ListSubheader>
          <Divider />
          {ehAdmin && (
            <MenuItem component={RouterLink} to="/admin" onClick={fechar} sx={{ minHeight: 44 }}>Admin</MenuItem>
          )}
          {!ehAdmin && (
            <MenuItem component={RouterLink} to="/meus-pedidos" onClick={fechar} sx={{ minHeight: 44 }}>Meus pedidos</MenuItem>
          )}
          <MenuItem component={RouterLink} to="/perfil" onClick={fechar} sx={{ minHeight: 44 }}>Meu perfil</MenuItem>
          <MenuItem onClick={() => { fechar(); aoSair() }} sx={{ minHeight: 44 }}>Sair</MenuItem>
        </Menu>
      </Box>

      <Box sx={{ display: { xs: 'none', sm: 'flex' }, alignItems: 'center', gap: 1, minWidth: 0 }}>
        <Typography noWrap sx={{ maxWidth: { sm: 180, md: 100, lg: 260 } }}>{nome}</Typography>
        {ehAdmin && <Button component={RouterLink} to="/admin">Admin</Button>}
        {!ehAdmin && <Button component={RouterLink} to="/meus-pedidos">Meus pedidos</Button>}
        <Button component={RouterLink} to="/perfil">Perfil</Button>
        <Button onClick={aoSair}>Sair</Button>
      </Box>
    </>
  )
}
