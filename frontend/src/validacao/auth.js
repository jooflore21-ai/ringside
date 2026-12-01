// Validação no cliente, com as mesmas regras da API (que continua sendo quem decide).

const FORMATO_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const caracteres = (texto) => [...texto].length
const bytes = (texto) => new TextEncoder().encode(texto).length

function erroDeEmail(email) {
  if (!email.trim()) return 'Informe seu e-mail.'
  if (!FORMATO_EMAIL.test(email.trim())) return 'Informe um e-mail válido.'
  return null
}

function erroDeSenhaNova(senha) {
  if (!senha) return 'Crie uma senha.'
  if (caracteres(senha) < 8) return 'Use pelo menos 8 caracteres.'
  if (caracteres(senha) > 72) return 'Use no máximo 72 caracteres.'
  if (bytes(senha) > 72) return 'Senha longa demais: letras acentuadas contam em dobro.'
  return null
}

// Devolve só os campos com problema: { campo: mensagem }.
const comProblema = (erros) => Object.fromEntries(Object.entries(erros).filter(([, mensagem]) => mensagem))

export function validarLogin({ email, senha }) {
  return comProblema({
    email: erroDeEmail(email),
    senha: senha ? null : 'Informe sua senha.',
  })
}

export function validarCadastro({ nome, email, senha, confirmacao }) {
  const tamanhoNome = caracteres(nome.trim())
  return comProblema({
    nome: tamanhoNome < 2 || tamanhoNome > 120 ? 'Informe um nome com 2 a 120 caracteres.' : null,
    email: erroDeEmail(email),
    senha: erroDeSenhaNova(senha),
    confirmacao: confirmacao && confirmacao === senha ? null : 'As senhas precisam ser iguais.',
  })
}
