import { useState } from 'react'
import { Box } from '@mui/material'

// Foto do produto, ou um espaço reservado com a inicial do nome quando não há foto
// (ou quando o endereço não carrega). A inicial é decorativa: o nome já está ao lado.
export default function ImagemProduto({ produto, sx, decorativa = false }) {
  const [falhou, setFalhou] = useState(false)
  const base = { bgcolor: 'action.hover', borderRadius: 1, overflow: 'hidden', flexShrink: 0, ...sx }

  if (produto.imagem_url && !falhou) {
    return (
      <Box sx={base}>
        <Box component="img" src={produto.imagem_url} alt={decorativa ? '' : produto.nome} loading="lazy"
          onError={() => setFalhou(true)} sx={{ display: 'block', width: '100%', height: '100%', objectFit: 'cover' }} />
      </Box>
    )
  }
  return (
    <Box aria-hidden="true" sx={{
      ...base, display: 'flex', alignItems: 'center', justifyContent: 'center',
      color: 'text.secondary', fontSize: '2rem', fontWeight: 800,
    }}>
      {produto.nome.slice(0, 1).toUpperCase()}
    </Box>
  )
}
