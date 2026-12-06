import { useEffect } from 'react'
import { IconButton, Stack, Typography } from '@mui/material'
import ChevronLeft from '@mui/icons-material/ChevronLeft'
import ChevronRight from '@mui/icons-material/ChevronRight'

// Anterior / próxima, com alvos de 44 px para o dedo. Some quando há uma página só.
export default function Paginacao({ pagina, total, tamanho, aoMudar }) {
  const totalPaginas = Math.max(1, Math.ceil(total / tamanho))
  // Página além do fim (endereço antigo ou itens que saíram do filtro): vai para a última que existe.
  const alemDoFim = total > 0 && pagina > totalPaginas
  useEffect(() => {
    if (alemDoFim) aoMudar(totalPaginas)
  }, [alemDoFim, totalPaginas]) // eslint-disable-line react-hooks/exhaustive-deps
  if (totalPaginas === 1) return null

  return (
    <Stack component="nav" aria-label="Paginação" direction="row" spacing={1} alignItems="center"
      justifyContent="center" sx={{ mt: 2 }}>
      <IconButton aria-label="Página anterior" aria-disabled={pagina <= 1 || undefined} sx={{ opacity: pagina <= 1 ? 0.4 : 1 }}
        onClick={() => pagina > 1 && aoMudar(pagina - 1)}>
        <ChevronLeft />
      </IconButton>
      <Typography aria-live="polite">{pagina} de {totalPaginas}</Typography>
      <IconButton aria-label="Próxima página" aria-disabled={pagina >= totalPaginas || undefined} sx={{ opacity: pagina >= totalPaginas ? 0.4 : 1 }}
        onClick={() => pagina < totalPaginas && aoMudar(pagina + 1)}>
        <ChevronRight />
      </IconButton>
    </Stack>
  )
}
