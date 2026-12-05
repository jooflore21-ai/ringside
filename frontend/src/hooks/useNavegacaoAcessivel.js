import { useEffect, useRef } from 'react'
import { useLocation } from 'react-router-dom'

const NOME = 'Ringside'

// Duas coisas que o navegador faria sozinho se cada tela fosse uma página de verdade:
// o título da aba acompanha o `h1`, e trocar de página leva o foco ao conteúdo.
export function useNavegacaoAcessivel() {
  const conteudo = useRef(null)
  const { pathname } = useLocation()
  const anterior = useRef(pathname)

  // O `h1` pode chegar depois (dados da API): observa o conteúdo.
  useEffect(() => {
    const atualizar = () => {
      const titulo = conteudo.current.querySelector('h1')?.textContent
      document.title = titulo ? `${titulo} — ${NOME}` : NOME
    }
    atualizar()
    const observador = new MutationObserver(atualizar)
    observador.observe(conteudo.current, { subtree: true, childList: true, characterData: true })
    return () => observador.disconnect()
  }, [])

  // Só quando o caminho muda; filtro e paginação (a parte depois do "?") não mexem no foco.
  useEffect(() => {
    if (anterior.current === pathname) return undefined
    anterior.current = pathname
    // A espera deixa a gaveta do menu fechar e o formulário da nova tela pegar o próprio foco.
    const espera = setTimeout(() => {
      const ativo = document.activeElement
      if (conteudo.current.contains(ativo) && ativo.matches('input, textarea, [role="combobox"]')) return
      conteudo.current.focus({ preventScroll: true })
      window.scrollTo(0, 0)
    }, 300)
    return () => clearTimeout(espera)
  }, [pathname])

  return conteudo
}
