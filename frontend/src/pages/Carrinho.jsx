import { useCallback, useEffect, useRef, useState } from 'react'
import { Alert, Button, Stack, Typography } from '@mui/material'
import { visuallyHidden } from '@mui/utils'
import { Link as RouterLink, useNavigate } from 'react-router-dom'
import { api, mensagemDeErro } from '../api/cliente'
import ItemCarrinho from '../components/ItemCarrinho'
import ResumoPedido from '../components/ResumoPedido'
import { useAuth } from '../contexts/AuthContext'
import { useCarrinho } from '../contexts/CarrinhoContext'
import { formatarPreco } from '../validacao/catalogo'

const MOTIVO = {
  estoque_insuficiente: (p) => `Só há ${p.disponivel} em estoque; você pediu ${p.solicitado}.`,
  indisponivel: () => 'Este produto não está mais à venda.',
}

export default function Carrinho() {
  const { itens, quantidadeTotal, totalCentavos, alterar, remover, limpar, atualizarProdutos } = useCarrinho()
  const { logado, ehAdmin, verificando } = useAuth()
  const navigate = useNavigate()

  const [avisos, setAvisos] = useState({}) // { [produtoId]: [{ gravidade, texto }] }
  const [indisponiveis, setIndisponiveis] = useState({}) // { [produtoId]: true }
  const [conferindo, setConferindo] = useState(itens.length > 0)
  const [falhaRede, setFalhaRede] = useState(false)
  const [enviando, setEnviando] = useState(false)
  const [erroPedido, setErroPedido] = useState(null)
  const [problemas, setProblemas] = useState([]) // lista do 409
  const enviandoRef = useRef(false)
  const [anuncio, setAnuncio] = useState('')
  const titulo = useRef(null)
  const lista = useRef(null)

  function removerItem(produto, posicao) {
    remover(produto.id)
    setAnuncio(`${produto.nome} removido do carrinho.`)
    // Depois da remoção, o foco vai ao item que ocupou o lugar (ou ao título).
    setTimeout(() => {
      const botoes = lista.current?.querySelectorAll('[aria-label^="Remover "]') ?? []
      const proximo = botoes[Math.min(posicao, botoes.length - 1)]
      ;(proximo ?? titulo.current)?.focus()
    })
  }
  const Anuncio = (
    <Typography role="status" sx={visuallyHidden}>
      {anuncio}
    </Typography>
  )
  const Titulo = <Typography variant="h4" component="h1" ref={titulo} tabIndex={-1}>Carrinho</Typography>
  const itensRef = useRef(itens)
  itensRef.current = itens

  // Confere com a API o preço e o estoque atuais de cada item (REQ-003).
  const conferir = useCallback(async () => {
    const guardados = itensRef.current
    if (guardados.length === 0) {
      setConferindo(false)
      return
    }
    setConferindo(true)
    setFalhaRede(false)
    const respostas = await Promise.allSettled(guardados.map((i) => api.get(`/produtos/${i.produto.id}`)))

    const novosAvisos = {}
    const novosIndisponiveis = {}
    const atuais = {}
    let semResposta = false
    respostas.forEach((r, indice) => {
      const { produto, quantidade } = guardados[indice]
      const lista = []
      if (r.status === 'rejected') {
        const status = r.reason.response?.status
        if (status === 404 || status === 422) {
          novosIndisponiveis[produto.id] = true
          lista.push({ gravidade: 'error', texto: 'Este produto saiu da loja.' })
        } else {
          semResposta = true
        }
      } else {
        const novo = r.value.data
        atuais[produto.id] = novo
        if (novo.estoque === 0) {
          novosIndisponiveis[produto.id] = true
          lista.push({ gravidade: 'error', texto: 'Este produto esgotou.' })
        } else {
          if (novo.preco !== produto.preco) {
            lista.push({ gravidade: 'warning',
              texto: `O preço mudou de ${formatarPreco(produto.preco)} para ${formatarPreco(novo.preco)}.` })
          }
          if (quantidade > novo.estoque) {
            lista.push({ gravidade: 'warning',
              texto: `Restam só ${novo.estoque}; ajustamos a quantidade de ${quantidade} para ${novo.estoque}.` })
          }
        }
      }
      if (lista.length) novosAvisos[produto.id] = lista
    })

    atualizarProdutos(atuais)
    // Soma aos avisos já mostrados: uma segunda conferência já vê o carrinho atualizado e não os apagaria.
    setAvisos((anteriores) => ({ ...anteriores, ...novosAvisos }))
    setIndisponiveis(novosIndisponiveis)
    setFalhaRede(semResposta)
    setConferindo(false)
  }, [atualizarProdutos])

  useEffect(() => {
    conferir()
  }, [conferir])

  async function finalizar() {
    if (enviandoRef.current) return // RN-14: nunca dois pedidos por duplo clique
    enviandoRef.current = true
    setEnviando(true)
    setErroPedido(null)
    setProblemas([])
    try {
      const corpo = { itens: itens.map((i) => ({ produto_id: i.produto.id, quantidade: i.quantidade })) }
      const { data } = await api.post('/pedidos', corpo)
      limpar()
      navigate('/pedido/confirmado', { replace: true, state: { pedido: data } })
    } catch (erro) {
      if (erro.response?.status === 409 && Array.isArray(erro.response.data?.itens)) {
        setProblemas(erro.response.data.itens)
        await conferir() // atualiza estoque e quantidades; o cliente ajusta e tenta de novo
      } else {
        setErroPedido(mensagemDeErro(erro))
      }
      enviandoRef.current = false
      setEnviando(false)
    }
  }

  if (itens.length === 0) {
    return (
      <Stack spacing={2} alignItems="flex-start">
        {Titulo}
        {Anuncio}
        <Typography color="text.secondary">Seu carrinho está vazio.</Typography>
        <Button variant="contained" component={RouterLink} to="/">Ver o catálogo</Button>
      </Stack>
    )
  }

  const temIndisponivel = itens.some((i) => indisponiveis[i.produto.id])
  const bloqueado = enviando || conferindo || temIndisponivel || falhaRede

  let acao
  if (verificando) {
    acao = <Button variant="contained" size="large" disabled>Verificando sua conta…</Button>
  } else if (ehAdmin) {
    acao = <Alert severity="info">Contas de administrador não fazem pedidos. Entre com uma conta de cliente.</Alert>
  } else if (!logado) {
    acao = (
      <Button variant="contained" size="large" component={RouterLink} to="/login" state={{ de: '/carrinho' }}>
        Entrar para finalizar
      </Button>
    )
  } else {
    acao = (
      <Button variant="contained" size="large" onClick={finalizar} disabled={bloqueado}>
        {enviando ? 'Enviando pedido…' : 'Finalizar pedido'}
      </Button>
    )
  }

  return (
    <Stack spacing={2}>
      {Titulo}
      {Anuncio}

      {falhaRede && (
        <Alert severity="warning" role="alert"
          action={<Button color="inherit" onClick={conferir} disabled={conferindo}>Tentar de novo</Button>}>
          Não foi possível conferir preço e estoque agora. Mostramos os itens guardados.
        </Alert>
      )}

      {problemas.length > 0 && (
        <Alert severity="error" role="alert">
          <Typography sx={{ fontWeight: 700 }}>Alguns itens não puderam ser atendidos. Nenhum pedido foi criado.</Typography>
          <ul style={{ margin: '4px 0 0', paddingLeft: 20 }}>
            {problemas.map((p) => (
              <li key={p.produto_id}>
                <strong>{p.nome ?? `Produto ${p.produto_id}`}</strong>: {MOTIVO[p.motivo]?.(p) ?? 'Não disponível.'}
              </li>
            ))}
          </ul>
        </Alert>
      )}

      {erroPedido && <Alert severity="error" role="alert">{erroPedido}</Alert>}

      <Stack component="ul" ref={lista} spacing={1.5} sx={{ p: 0, m: 0 }} aria-label="Itens do carrinho">
        {itens.map((item, posicao) => (
          <ItemCarrinho key={item.produto.id} item={item} avisos={avisos[item.produto.id]}
            indisponivel={Boolean(indisponiveis[item.produto.id])} desabilitado={enviando}
            aoAlterar={(q) => alterar(item.produto.id, q)} aoRemover={() => removerItem(item.produto, posicao)} />
        ))}
      </Stack>

      <ResumoPedido quantidade={quantidadeTotal} totalCentavos={totalCentavos}>
        {acao}
        {temIndisponivel && logado && !ehAdmin && (
          <Typography variant="body2" color="text.secondary">Remova os itens indisponíveis para finalizar.</Typography>
        )}
      </ResumoPedido>
    </Stack>
  )
}
