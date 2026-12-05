import { useRef } from 'react'
import { Alert, Button, FormControlLabel, MenuItem, Stack, Switch, TextField, Typography } from '@mui/material'
import { api } from '../../api/cliente'
import { useFormulario } from '../../hooks/useFormulario'
import { paraPrecoApi, paraPrecoCampo, validarProduto } from '../../validacao/catalogo'

const VINCULOS = [
  { nome: 'evento_id', rotulo: 'Evento', lista: 'eventos' },
  { nome: 'lutador_id', rotulo: 'Lutador', lista: 'lutadores' },
  { nome: 'faccao_id', rotulo: 'Facção', lista: 'faccoes' },
  { nome: 'cinturao_id', rotulo: 'Cinturão', lista: 'cinturoes' },
]
const SEM_VINCULOS = Object.fromEntries(VINCULOS.map((v) => [v.nome, '']))
const VAZIO = {
  nome: '', categoria_id: '', preco: '', estoque: '', descricao: '', imagem_url: '', ativo: true, ...SEM_VINCULOS,
}

function valoresDo(produto) {
  if (!produto) return VAZIO
  return {
    nome: produto.nome,
    categoria_id: produto.categoria.id,
    preco: paraPrecoCampo(produto.preco),
    estoque: String(produto.estoque),
    descricao: produto.descricao ?? '',
    imagem_url: produto.imagem_url ?? '',
    ativo: produto.ativo,
    ...Object.fromEntries(VINCULOS.map((v) => [v.nome, produto[v.nome] ?? ''])),
  }
}

// Formulário de produto em uma coluna, com o teclado certo para cada campo.
// `categorias` já vem filtrada pela tela: as ativas, mais a atual do produto.
export default function FormProduto({ produto, categorias, tema, aoSalvar, aoCancelar }) {
  const editando = Boolean(produto)
  const estoqueLido = useRef(produto?.estoque)
  const { formulario, aoEnviar, campo, interruptor, definir, erroGeral, enviando } = useFormulario({
    inicial: valoresDo(produto),
    validar: validarProduto,
    enviar: async (v) => {
      const corpo = {
        nome: v.nome.trim(),
        descricao: v.descricao.trim() || null,
        preco: paraPrecoApi(v.preco),
        estoque: Number(v.estoque),
        categoria_id: v.categoria_id,
        imagem_url: v.imagem_url.trim() || null,
        ativo: v.ativo,
        ...Object.fromEntries(VINCULOS.map(({ nome }) => [nome, v[nome] || null])),
      }
      if (!editando) await api.post('/produtos', corpo)
      else {
        try {
          await api.put(`/produtos/${produto.id}`, { ...corpo, estoque_lido: estoqueLido.current })
        } catch (e) {
          // Houve venda ou devolução: traz o estoque de agora, sem perder o resto do que foi digitado.
          if (e.response?.status === 409) {
            const { data } = await api.get(`/admin/produtos/${produto.id}`)
            if (data.estoque !== estoqueLido.current) {
              estoqueLido.current = data.estoque
              definir('estoque', String(data.estoque))
            }
          }
          throw e
        }
      }
      aoSalvar()
    },
  })

  return (
    <Stack component="form" ref={formulario} onSubmit={aoEnviar} noValidate spacing={2} sx={{ maxWidth: 560 }}>
      {erroGeral && <Alert severity="error" role="alert">{erroGeral}</Alert>}
      <TextField {...campo('nome')} label="Nome" autoComplete="off" />
      <TextField {...campo('categoria_id')} select label="Categoria"
        helperText={campo('categoria_id').helperText
          ?? (categorias.length === 0 ? 'Crie uma categoria ativa antes de cadastrar produtos.' : undefined)}>
        {categorias.map((c) => (
          <MenuItem key={c.id} value={c.id} sx={{ minHeight: 44 }}>{c.nome}{c.ativo ? '' : ' (inativa)'}</MenuItem>
        ))}
      </TextField>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
        <TextField {...campo('preco')} label="Preço (R$)" autoComplete="off"
          slotProps={{ htmlInput: { inputMode: 'decimal' } }} />
        <TextField {...campo('estoque')} label="Estoque" autoComplete="off"
          slotProps={{ htmlInput: { inputMode: 'numeric' } }} />
      </Stack>
      <TextField {...campo('descricao')} required={false} label="Descrição (opcional)" multiline minRows={3} />
      <TextField {...campo('imagem_url')} required={false} label="Endereço da imagem (opcional)" type="url"
        autoComplete="off" slotProps={{ htmlInput: { autoCapitalize: 'none', spellCheck: false } }} />
      <Typography variant="subtitle1" component="h2">Ligações com o tema (opcionais, pode escolher mais de uma)</Typography>
      {VINCULOS.map(({ nome, rotulo, lista }) => (
        <TextField key={nome} {...campo(nome)} required={false} select label={rotulo}>
          <MenuItem value="" sx={{ minHeight: 44 }}>Nenhum</MenuItem>
          {tema[lista].map((r) => (
            <MenuItem key={r.id} value={r.id} sx={{ minHeight: 44, whiteSpace: 'normal' }}>
              {r.nome_ringue ?? r.nome}{r.ativo ? '' : ' (fora do ar)'}
            </MenuItem>
          ))}
        </TextField>
      ))}
      <FormControlLabel label="Produto ativo" control={<Switch {...interruptor('ativo')} />} />
      <Stack direction={{ xs: 'column-reverse', sm: 'row' }} spacing={1} justifyContent="flex-end">
        <Button onClick={aoCancelar} disabled={enviando}>Cancelar</Button>
        <Button type="submit" variant="contained" size="large" disabled={enviando}>
          {enviando ? 'Salvando…' : 'Salvar produto'}
        </Button>
      </Stack>
    </Stack>
  )
}
