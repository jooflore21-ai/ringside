import { useEffect, useState } from 'react'
import { InputAdornment, MenuItem, Stack, TextField } from '@mui/material'
import Search from '@mui/icons-material/Search'

const ESPERA_DIGITACAO = 400

// Busca e filtro de categoria. Os valores moram na URL (o pai decide); a busca só
// é enviada 400 ms depois da última tecla, para não consultar a API a cada letra.
export default function FiltrosCatalogo({ busca, categoria, categorias, aoMudarBusca, aoMudarCategoria }) {
  const [texto, setTexto] = useState(busca)

  useEffect(() => {
    if (texto.trim() === busca) return undefined
    const espera = setTimeout(() => aoMudarBusca(texto.trim()), ESPERA_DIGITACAO)
    return () => clearTimeout(espera)
  }, [texto, busca, aoMudarBusca])

  // Voltar do navegador ou "Limpar filtros" mudam a URL: o campo acompanha, sem apagar o que a pessoa digita.
  useEffect(() => {
    setTexto((atual) => (atual.trim() === busca ? atual : busca))
  }, [busca])

  return (
    <Stack component="form" role="search" aria-label="Buscar produtos" onSubmit={(e) => e.preventDefault()}
      direction={{ xs: 'column', md: 'row' }} spacing={2}>
      <TextField type="search" label="Buscar produto" value={texto} onChange={(e) => setTexto(e.target.value)}
        fullWidth autoComplete="off"
        slotProps={{
          htmlInput: { maxLength: 100, enterKeyHint: 'search' },
          input: { startAdornment: <InputAdornment position="start"><Search aria-hidden="true" /></InputAdornment> },
        }} />
      <TextField select label="Categoria" value={categoria} onChange={(e) => aoMudarCategoria(e.target.value)}
        sx={{ minWidth: { md: 240 } }} fullWidth>
        <MenuItem value="" sx={{ minHeight: 44 }}>Todas</MenuItem>
        {categorias.map((c) => <MenuItem key={c.id} value={String(c.id)} sx={{ minHeight: 44 }}>{c.nome}</MenuItem>)}
      </TextField>
    </Stack>
  )
}
