import { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react'

const CarrinhoContext = createContext(null)

export const CHAVE_CARRINHO = 'ringside.carrinho.v1'
export const MAXIMO_PRODUTOS = 20

// Decisão de projeto (RN-01): o carrinho vive só no front-end, no localStorage.
// O visitante monta o carrinho sem conta, e nada nele é confiável de qualquer jeito:
// o servidor recalcula preço, total e estoque ao fechar o pedido.

// Guarda só o que a tela precisa para exibir. O resto do produto é descartado.
function resumirProduto(produto) {
  return {
    id: produto.id,
    nome: produto.nome,
    preco: String(produto.preco),
    estoque: produto.estoque,
    imagem_url: produto.imagem_url ?? null,
  }
}

const inteiroPositivo = (n) => Number.isInteger(n) && n >= 1 && n <= 2147483647

function itemValido(i) {
  const p = i?.produto
  return Boolean(p)
    && inteiroPositivo(p.id)
    && typeof p.nome === 'string' && p.nome.length > 0
    && typeof p.preco === 'string' && /^\d{1,8}(\.\d{1,2})?$/.test(p.preco)
    && Number.isInteger(p.estoque) && p.estoque >= 0
    && (p.imagem_url === null || typeof p.imagem_url === 'string')
    && inteiroPositivo(i.quantidade) && i.quantidade <= Math.max(p.estoque, 1)
}

// Conteúdo ilegível ou inválido vale como carrinho vazio (RN-02).
export function lerCarrinho() {
  try {
    const lido = JSON.parse(localStorage.getItem(CHAVE_CARRINHO))
    if (!Array.isArray(lido) || lido.length > MAXIMO_PRODUTOS || !lido.every(itemValido)) return []
    const ids = lido.map((i) => i.produto.id)
    return new Set(ids).size === ids.length ? lido : []
  } catch {
    return []
  }
}

// Soma em centavos: com número decimal, 3 × 0,10 dá 0,30000000000000004.
const centavos = (preco) => Math.round(Number(preco) * 100)

export function CarrinhoProvider({ children }) {
  const [itens, setItens] = useState(lerCarrinho) // [{ produto, quantidade }]

  useEffect(() => {
    try {
      if (itens.length === 0) localStorage.removeItem(CHAVE_CARRINHO)
      else localStorage.setItem(CHAVE_CARRINHO, JSON.stringify(itens))
    } catch {
      // Armazenamento cheio ou bloqueado: o carrinho continua valendo nesta aba.
    }
  }, [itens])

  // Outra aba mudou o carrinho: segue o que está guardado.
  useEffect(() => {
    const aoMudar = (e) => {
      if (e.key === CHAVE_CARRINHO || e.key === null) setItens(lerCarrinho())
    }
    window.addEventListener('storage', aoMudar)
    return () => window.removeEventListener('storage', aoMudar)
  }, [])

  // Ações estáveis: telas as usam em efeitos sem disparar tudo de novo a cada mudança do carrinho.
  const itensRef = useRef(itens)
  itensRef.current = itens
  const acoes = useMemo(() => ({
    // Devolve false quando o produto novo não cabe (20 produtos diferentes) ou está esgotado.
    adicionar(produto, quantidade = 1) {
      const atuais = itensRef.current
      const existente = atuais.find((i) => i.produto.id === produto.id)
      if (!existente && atuais.length >= MAXIMO_PRODUTOS) return false
      if (produto.estoque < 1) return false
      setItens((anteriores) => {
        const atual = anteriores.find((i) => i.produto.id === produto.id)
        const nova = Math.min((atual?.quantidade ?? 0) + quantidade, produto.estoque)
        const resumo = resumirProduto(produto)
        if (atual) return anteriores.map((i) => (i.produto.id === produto.id ? { produto: resumo, quantidade: nova } : i))
        return [...anteriores, { produto: resumo, quantidade: nova }]
      })
      return true
    },
    alterar(produtoId, quantidade) {
      setItens((atuais) => atuais.map((i) =>
        i.produto.id === produtoId
          ? { ...i, quantidade: Math.max(1, Math.min(quantidade, Math.max(i.produto.estoque, 1))) }
          : i))
    },
    remover(produtoId) {
      setItens((atuais) => atuais.filter((i) => i.produto.id !== produtoId))
    },
    limpar() {
      setItens([])
    },
    // Aplica o que a API disse sobre os produtos: { [id]: produto atual }.
    // Ids ausentes do mapa ficam como estão (a tela decide o que fazer com eles).
    atualizarProdutos(atuais) {
      setItens((anteriores) => anteriores.map((i) => {
        const novo = atuais[i.produto.id]
        if (!novo) return i
        const resumo = resumirProduto(novo)
        return { produto: resumo, quantidade: Math.max(1, Math.min(i.quantidade, Math.max(resumo.estoque, 1))) }
      }))
    },
  }), [])

  const valor = useMemo(() => {
    const totalCentavos = itens.reduce((soma, i) => soma + centavos(i.produto.preco) * i.quantidade, 0)
    return {
      ...acoes,
      itens,
      quantidadeTotal: itens.reduce((soma, i) => soma + i.quantidade, 0),
      totalCentavos,
      totalPrevia: totalCentavos / 100,
    }
  }, [itens, acoes])

  return <CarrinhoContext.Provider value={valor}>{children}</CarrinhoContext.Provider>
}

export const useCarrinho = () => useContext(CarrinhoContext)
