import { Button, Stack } from '@mui/material'
import { useNavigate, useParams } from 'react-router-dom'
import { api } from '../../api/cliente'
import { listarTudo } from '../../api/listarTudo'
import CabecalhoAdmin from '../../components/CabecalhoAdmin'
import EstadoRequisicao from '../../components/EstadoRequisicao'
import { useCarregar } from '../../hooks/useCarregar'
import FormProduto from './FormProduto'

const AREAS = ['eventos', 'lutadores', 'faccoes', 'cinturoes']

// Serve para criar (/admin/produtos/novo) e editar (/admin/produtos/:id).
export default function AdminProdutoForm() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { dados, carregando, erro, recarregar } = useCarregar(async (signal) => {
    const [categorias, produto, ...listas] = await Promise.all([
      api.get('/admin/categorias', { signal }).then((r) => r.data),
      id ? api.get(`/admin/produtos/${id}`, { signal }).then((r) => r.data) : null,
      ...AREAS.map((area) => listarTudo(`/admin/${area}`, signal)),
    ])
    return { categorias, produto, tema: Object.fromEntries(AREAS.map((area, i) => [area, listas[i]])) }
  }, [id])

  const voltar = () => navigate('/admin/produtos')
  const salvou = () => navigate('/admin/produtos', { state: { aviso: 'Produto salvo.' } })

  // Escolher categoria: as ativas, mais a atual do produto (mesmo inativa) para não perdê-la na edição.
  const categorias = (dados?.categorias ?? []).filter(
    (c) => c.ativo || c.id === dados?.produto?.categoria.id,
  )

  return (
    <>
      <CabecalhoAdmin titulo={id ? 'Editar produto' : 'Novo produto'} voltarPara="/admin/produtos" rotuloVoltar="Produtos" />
      <EstadoRequisicao carregando={carregando} erro={erro}>
        {dados && <FormProduto produto={dados.produto} categorias={categorias} tema={dados.tema}
          aoSalvar={salvou} aoCancelar={voltar} />}
      </EstadoRequisicao>
      {erro && <Stack sx={{ mt: 2 }} direction="row"><Button variant="contained" onClick={recarregar}>Tentar de novo</Button></Stack>}
    </>
  )
}
