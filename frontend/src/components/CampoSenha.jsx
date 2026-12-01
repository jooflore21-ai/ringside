import { useState } from 'react'
import { IconButton, InputAdornment, TextField } from '@mui/material'
import Visibility from '@mui/icons-material/Visibility'
import VisibilityOff from '@mui/icons-material/VisibilityOff'

// Mostrar a senha ajuda quem digita no teclado do celular.
export default function CampoSenha({ label, ...props }) {
  const [visivel, setVisivel] = useState(false)

  return (
    <TextField
      {...props}
      label={label}
      type={visivel ? 'text' : 'password'}
      slotProps={{
        htmlInput: { autoCapitalize: 'none', spellCheck: false },
        input: {
          endAdornment: (
            <InputAdornment position="end">
              <IconButton edge="end" aria-label={`Mostrar o campo ${label}`} aria-pressed={visivel}
                onClick={() => setVisivel((atual) => !atual)}>
                {visivel ? <VisibilityOff /> : <Visibility />}
              </IconButton>
            </InputAdornment>
          ),
        },
      }}
    />
  )
}
