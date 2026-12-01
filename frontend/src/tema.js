import { createTheme, responsiveFontSizes } from '@mui/material/styles'

// Mobile first: alvos de toque com pelo menos 44 px em todo o app.
const ALVO_TOQUE = 44

// O vermelho do ringue tem pouco contraste como cor de texto no fundo escuro;
// texto e links usam este tom mais claro.
const VERMELHO_TEXTO = '#FF8A80'

// Identidade visual do nicho: escuro como arena, vermelho de ringue, dourado de cinturão.
const base = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: '#D32F2F', light: VERMELHO_TEXTO },
    secondary: { main: '#FFC107' },
    background: { default: '#121212', paper: '#1E1E1E' },
  },
  typography: {
    fontFamily: '"Roboto", "Arial", sans-serif',
    h1: { fontWeight: 800, letterSpacing: 1 },
    h2: { fontWeight: 800, letterSpacing: 1 },
  },
  shape: { borderRadius: 8 },
  components: {
    MuiButton: {
      styleOverrides: { root: { minHeight: ALVO_TOQUE }, textPrimary: { color: VERMELHO_TEXTO } },
    },
    MuiLink: { styleOverrides: { root: { color: VERMELHO_TEXTO, textDecorationColor: 'currentColor' } } },
    MuiIconButton: { styleOverrides: { root: { minWidth: ALVO_TOQUE, minHeight: ALVO_TOQUE } } },
  },
})

// Os títulos começam em tamanho de celular e crescem nas telas maiores.
export const tema = responsiveFontSizes(base)
