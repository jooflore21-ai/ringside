import { Alert, Box, Button, CircularProgress, Stack, Typography } from '@mui/material'

// Moldura dos formulários de acesso. No celular ocupa a largura toda;
// a partir de "sm" vira um cartão estreito no centro.
export default function CartaoFormulario({ titulo, aviso, formulario, rotuloBotao, rotuloEnviando, children, rodape }) {
  const { enviando, erroGeral, aoEnviar } = formulario

  return (
    <Box sx={{
      maxWidth: 440, mx: 'auto',
      p: { xs: 0, sm: 4 },
      bgcolor: { sm: 'background.paper' },
      borderRadius: { sm: 1 },
      boxShadow: { sm: 3 },
    }}>
      <Typography variant="h4" component="h1" gutterBottom>{titulo}</Typography>
      <Stack component="form" ref={formulario.formulario} onSubmit={aoEnviar} noValidate spacing={2}>
        {aviso && !erroGeral && <Alert severity={aviso.tipo}>{aviso.texto}</Alert>}
        {erroGeral && <Alert severity="error" role="alert">{erroGeral}</Alert>}
        {children}
        <Button type="submit" variant="contained" size="large" fullWidth disabled={enviando}
          startIcon={enviando ? <CircularProgress size={18} color="inherit" aria-hidden="true" /> : null}>
          {enviando ? rotuloEnviando : rotuloBotao}
        </Button>
      </Stack>
      <Typography sx={{ mt: 2 }} textAlign="center">{rodape}</Typography>
    </Box>
  )
}
