import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'

// Com mudanças por salvar, toda saída pede confirmação: botões da tela (`sair`), links do
// site e fechar ou recarregar a aba. `saida` não nula significa "mostre o diálogo".
export function useSaidaProtegida(pendente) {
  const navigate = useNavigate()
  const [saida, setSaida] = useState(null)

  const sair = useCallback((acao) => {
    if (pendente) setSaida(() => acao)
    else acao()
  }, [pendente])

  useEffect(() => {
    if (!pendente) return undefined
    function aoClicar(e) {
      const link = e.target.closest?.('a[href]')
      if (!link || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || link.target === '_blank') return
      if (link.origin !== window.location.origin || link.pathname === window.location.pathname) return
      e.preventDefault()
      e.stopPropagation()
      const destino = `${link.pathname}${link.search}${link.hash}`
      setSaida(() => () => navigate(destino))
    }
    const antesDeFechar = (e) => {
      e.preventDefault()
      e.returnValue = ''
    }
    document.addEventListener('click', aoClicar, true)
    window.addEventListener('beforeunload', antesDeFechar)
    return () => {
      document.removeEventListener('click', aoClicar, true)
      window.removeEventListener('beforeunload', antesDeFechar)
    }
  }, [pendente, navigate])

  return {
    sair,
    saida,
    desistir: () => setSaida(null),
    confirmar: async () => {
      setSaida(null)
      saida()
    },
  }
}
