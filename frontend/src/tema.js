import { createTheme, responsiveFontSizes } from '@mui/material/styles'

// Mobile first: alvos de toque com pelo menos 44 px em todo o app.
const ALVO_TOQUE = 44

// O vermelho do ringue tem pouco contraste como cor de texto no fundo escuro;
// texto e links usam este tom mais claro.
const VERMELHO_TEXTO = '#FF8A80'
// Foco em dourado: aparece no fundo escuro e não se confunde com o vermelho de erro.
const DOURADO = '#FFC107'
const CONTORNO = { outline: `2px solid ${DOURADO}`, outlineOffset: 2 }
const BORDA_CAMPO = 'rgba(255, 255, 255, 0.4)' // pelo menos 3:1 com o fundo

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
    MuiCssBaseline: {
      styleOverrides: { 'a:focus-visible, button:focus-visible': CONTORNO, 'main:focus': { outline: 'none' } },
    },
    MuiButtonBase: { styleOverrides: { root: { '&.Mui-focusVisible': CONTORNO } } },
    // O cartão corta o que passa da borda: o contorno vai por dentro.
    MuiCardActionArea: { styleOverrides: { root: { '&.Mui-focusVisible': { outlineOffset: -2 } } } },
    MuiButton: {
      styleOverrides: {
        root: { minHeight: ALVO_TOQUE },
        textPrimary: { color: VERMELHO_TEXTO },
        outlinedPrimary: { color: VERMELHO_TEXTO, borderColor: VERMELHO_TEXTO },
      },
    },
    MuiTab: { styleOverrides: { root: { '&.Mui-selected': { color: VERMELHO_TEXTO } } } },
    MuiFormLabel: { styleOverrides: { root: { '&.Mui-focused:not(.Mui-error)': { color: DOURADO } } } },
    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-notchedOutline': { borderColor: BORDA_CAMPO },
          '&.Mui-focused:not(.Mui-error) .MuiOutlinedInput-notchedOutline': { borderColor: DOURADO },
          '&.Mui-error .MuiOutlinedInput-notchedOutline': { borderColor: '#F44336' },
        },
        // O preenchimento automático do navegador não pinta o campo de azul.
        input: {
          '&:-webkit-autofill': { WebkitBoxShadow: '0 0 0 100px #121212 inset', WebkitTextFillColor: '#fff' },
        },
      },
    },
    MuiLink: { styleOverrides: { root: { color: VERMELHO_TEXTO, textDecorationColor: 'currentColor' } } },
    MuiIconButton: { styleOverrides: { root: { minWidth: ALVO_TOQUE, minHeight: ALVO_TOQUE } } },
  },
})

// Os títulos começam em tamanho de celular e crescem nas telas maiores.
export const tema = responsiveFontSizes(base)
