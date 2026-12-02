import { useCallback, useEffect, useState } from 'react'
import { mensagemDeErro } from '../api/cliente'

// Carrega dados da API e expõe os três estados que toda tela precisa tratar:
// carregando, erro e dados. `buscar` recebe um AbortSignal e devolve os dados.
// Refaz a busca quando `dependencias` mudam (ex.: a página de uma lista).
export function useCarregar(buscar, dependencias = []) {
  const [dados, setDados] = useState(null)
  const [carregando, setCarregando] = useState(true)
  const [erro, setErro] = useState(null)
  const [tentativa, setTentativa] = useState(0)

  useEffect(() => {
    const controle = new AbortController()
    setCarregando(true)
    setErro(null)
    buscar(controle.signal)
      .then(setDados)
      .catch((e) => {
        // Resposta de uma busca já substituída (ex.: troca rápida de página) é ignorada.
        if (!controle.signal.aborted) setErro(mensagemDeErro(e))
      })
      .finally(() => {
        if (!controle.signal.aborted) setCarregando(false)
      })
    return () => controle.abort()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...dependencias, tentativa])

  const recarregar = useCallback(() => setTentativa((n) => n + 1), [])
  return { dados, carregando, erro, recarregar }
}
