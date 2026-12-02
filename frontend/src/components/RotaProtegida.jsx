import { Button, Stack } from '@mui/material'
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import EstadoRequisicao from './EstadoRequisicao'

// Proteção no front é só experiência de uso. A segurança real está no back-end.
export default function RotaProtegida({ somenteAdmin = false }) {
  const { logado, ehAdmin, verificando, erroSessao, sessaoExpirada, verificar } = useAuth()
  const local = useLocation()

  // Espera o /auth/me antes de decidir: recarregar a página não expulsa quem está logado.
  if (verificando) return <EstadoRequisicao carregando />
  if (erroSessao) {
    return (
      <Stack spacing={2} alignItems="flex-start">
        <EstadoRequisicao erro={erroSessao} />
        <Button variant="contained" onClick={verificar}>Tentar de novo</Button>
      </Stack>
    )
  }
  if (!logado) {
    return <Navigate to="/login" replace state={{ de: local.pathname + local.search, sessaoExpirada }} />
  }
  if (somenteAdmin && !ehAdmin) return <Navigate to="/" replace />
  return <Outlet />
}
