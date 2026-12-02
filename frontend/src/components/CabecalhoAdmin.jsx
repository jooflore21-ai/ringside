import { Button, Stack, Typography } from '@mui/material'
import ArrowBack from '@mui/icons-material/ArrowBack'
import { Link as RouterLink } from 'react-router-dom'

// Título da tela administrativa, com o caminho de volta e a ação principal ao lado.
// No celular o botão de ação fica abaixo do título se não couber.
export default function CabecalhoAdmin({ titulo, voltarPara = '/admin', rotuloVoltar = 'Administração', acao }) {
  return (
    <>
      <Button component={RouterLink} to={voltarPara} startIcon={<ArrowBack />} sx={{ mb: 1, ml: -1 }}>
        {rotuloVoltar}
      </Button>
      <Stack direction="row" spacing={2} alignItems="center" justifyContent="space-between" flexWrap="wrap"
        useFlexGap sx={{ mb: 2 }}>
        <Typography variant="h4" component="h1">{titulo}</Typography>
        {acao}
      </Stack>
    </>
  )
}
