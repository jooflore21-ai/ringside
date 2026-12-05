import { api } from './cliente'

const POR_PAGINA = 50 // o máximo que a API entrega

// Todas as páginas de uma lista, para preencher listas de escolha (selects).
export async function listarTudo(url, signal, params = {}) {
  const itens = []
  for (let pagina = 1; ; pagina += 1) {
    const { data } = await api.get(url, { params: { ...params, pagina, tamanho: POR_PAGINA }, signal })
    itens.push(...data.itens)
    if (data.itens.length === 0 || itens.length >= data.total) return itens
  }
}
