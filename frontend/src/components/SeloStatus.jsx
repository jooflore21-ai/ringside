import { Chip } from '@mui/material'

// O texto diz o estado; a cor só reforça (não depende só da cor para ser entendido).
export default function SeloStatus({ ativo }) {
  return <Chip size="small" color={ativo ? 'success' : 'default'} variant={ativo ? 'filled' : 'outlined'}
    label={ativo ? 'Ativo' : 'Inativo'} />
}
