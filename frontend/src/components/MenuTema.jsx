import { useState } from 'react'
import { Box, Button, Drawer, IconButton, List, ListItemButton, ListItemText } from '@mui/material'
import MenuIcon from '@mui/icons-material/Menu'
import { Link as RouterLink, useLocation } from 'react-router-dom'

const AREAS = [
  { para: '/eventos', rotulo: 'Eventos' },
  { para: '/lutadores', rotulo: 'Lutadores' },
  { para: '/faccoes', rotulo: 'Facções' },
  { para: '/cinturoes', rotulo: 'Cinturões' },
]

// Mobile first: no celular, um botão abre uma gaveta; a partir de "md" os links ficam na barra.
export default function MenuTema() {
  const [aberto, setAberto] = useState(false)
  const { pathname } = useLocation()
  const atual = (para) => (pathname.startsWith(para) ? 'page' : undefined)

  return (
    <>
      <IconButton aria-label="Abrir menu" aria-expanded={aberto} onClick={() => setAberto(true)}
        sx={{ display: { xs: 'inline-flex', md: 'none' }, ml: -1 }}>
        <MenuIcon />
      </IconButton>
      <Drawer open={aberto} onClose={() => setAberto(false)}
        slotProps={{ paper: { role: 'dialog', 'aria-modal': true, 'aria-label': 'Menu' } }}>
        <List component="nav" aria-label="Áreas do site" sx={{ width: 240 }}>
          {[{ para: '/', rotulo: 'Loja' }, ...AREAS].map(({ para, rotulo }) => (
            <ListItemButton key={para} component={RouterLink} to={para} onClick={() => setAberto(false)}
              aria-current={(para === '/' ? pathname === '/' : atual(para)) ? 'page' : undefined}
              selected={para === '/' ? pathname === '/' : Boolean(atual(para))} sx={{ minHeight: 48 }}>
              <ListItemText primary={rotulo} />
            </ListItemButton>
          ))}
        </List>
      </Drawer>
      <Box sx={{ display: { xs: 'none', md: 'flex' }, order: 1, flexGrow: 1 }}>
        {AREAS.map(({ para, rotulo }) => (
          <Button key={para} color="inherit" component={RouterLink} to={para} aria-current={atual(para)}
            sx={{ fontWeight: atual(para) ? 800 : 500 }}>
            {rotulo}
          </Button>
        ))}
      </Box>
    </>
  )
}
