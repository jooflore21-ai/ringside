import { useRef, useState } from 'react'
import { errosPorCampo, mensagemDeErro } from '../api/cliente'

// Estado comum dos formulários: valores, erros por campo, erro geral e envio.
export function useFormulario({ inicial, validar, enviar, campoDoConflito }) {
  const [valores, setValores] = useState(inicial)
  const [erros, setErros] = useState({})
  const [erroGeral, setErroGeral] = useState(null)
  const [enviando, setEnviando] = useState(false)
  const formulario = useRef(null)

  // Leva o foco ao primeiro campo com erro (teclado e leitor de tela).
  function mostrarErros(novos) {
    setErros(novos)
    const primeiro = Object.keys(inicial).find((nome) => novos[nome])
    const elemento = formulario.current?.elements.namedItem(primeiro)
    // A lista suspensa do MUI guarda o valor num input escondido; o foco vai para o botão dela.
    const alvo = elemento?.type === 'hidden' ? elemento.parentElement.querySelector('[role="combobox"]') : elemento
    alvo?.focus()
  }

  async function aoEnviar(evento) {
    evento.preventDefault()
    if (enviando) return
    setErroGeral(null)
    const problemas = validar(valores)
    if (Object.keys(problemas).length) return mostrarErros(problemas)

    setErros({})
    setEnviando(true)
    try {
      await enviar(valores)
    } catch (erro) {
      // 422 vem campo a campo; 409 aponta o campo repetido; o resto vira um alerta.
      const daApi = errosPorCampo(erro)
      if (campoDoConflito && erro.response?.status === 409) daApi[campoDoConflito] = mensagemDeErro(erro)
      if (Object.keys(inicial).some((nome) => daApi[nome])) mostrarErros(daApi)
      else setErroGeral(mensagemDeErro(erro))
    } finally {
      setEnviando(false)
    }
  }

  // Esvazia o formulário (ex.: depois de trocar a senha).
  const limpar = () => {
    setValores(inicial)
    setErros({})
    setErroGeral(null)
  }

  // Troca um valor por código (ex.: o estoque que mudou no servidor).
  const definir = (nome, valor) => setValores((atuais) => ({ ...atuais, [nome]: valor }))

  // Props prontas para um TextField.
  const campo = (nome) => ({
    id: nome,
    name: nome,
    value: valores[nome],
    onChange: (evento) => {
      setValores((atuais) => ({ ...atuais, [nome]: evento.target.value }))
      setErros((atuais) => ({ ...atuais, [nome]: undefined }))
    },
    error: Boolean(erros[nome]),
    helperText: erros[nome],
    required: true,
    fullWidth: true,
  })

  // Props prontas para um Switch ou Checkbox.
  const interruptor = (nome) => ({
    name: nome,
    checked: valores[nome],
    onChange: (evento) => setValores((atuais) => ({ ...atuais, [nome]: evento.target.checked })),
  })

  return { formulario, aoEnviar, campo, interruptor, definir, limpar, erroGeral, enviando }
}
