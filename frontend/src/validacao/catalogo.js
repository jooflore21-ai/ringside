// Validação no cliente, com as mesmas regras da API (que continua sendo quem decide).

const INT_MAXIMO = 2_147_483_647
const caracteres = (texto) => [...texto].length
const comProblema = (erros) => Object.fromEntries(Object.entries(erros).filter(([, mensagem]) => mensagem))

// Aceita "79,90" e "79.90"; devolve sempre com ponto, como a API espera.
export function paraPrecoApi(texto) {
  return texto.trim().replace(',', '.')
}

// "79.90" (da API) vira "79,90" para o campo de texto.
export function paraPrecoCampo(precoApi) {
  return String(precoApi ?? '').replace('.', ',')
}

export function formatarPreco(precoApi) {
  return Number(precoApi).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

function erroDePreco(texto) {
  const valor = paraPrecoApi(texto)
  if (!valor) return 'Informe o preço.'
  if (!/^\d{1,8}(\.\d{1,2})?$/.test(valor)) return 'Use apenas números, com até 2 casas decimais (ex.: 79,90).'
  if (Number(valor) <= 0) return 'O preço deve ser maior que zero.'
  return null
}

function erroDeEstoque(texto) {
  const valor = texto.trim()
  if (!valor) return 'Informe o estoque.'
  if (!/^\d+$/.test(valor) || Number(valor) > INT_MAXIMO) return 'Use um número inteiro, de 0 para cima.'
  return null
}

function erroDeImagem(texto) {
  const valor = texto.trim()
  if (!valor) return null
  if (caracteres(valor) > 500) return 'Use no máximo 500 caracteres.'
  try {
    const { protocol } = new URL(valor)
    if (protocol === 'http:' || protocol === 'https:') return null
  } catch { /* cai na mensagem abaixo */ }
  return 'Informe um endereço que comece com http:// ou https://.'
}

export function validarCategoria({ nome }) {
  const tamanho = caracteres(nome.trim())
  return comProblema({
    nome: tamanho < 2 || tamanho > 80 ? 'Informe um nome com 2 a 80 caracteres.' : null,
  })
}

export function validarProduto({ nome, descricao, preco, estoque, categoria_id: categoria, imagem_url: imagem }) {
  const tamanhoNome = caracteres(nome.trim())
  return comProblema({
    nome: tamanhoNome < 2 || tamanhoNome > 150 ? 'Informe um nome com 2 a 150 caracteres.' : null,
    categoria_id: categoria ? null : 'Escolha uma categoria.',
    preco: erroDePreco(preco),
    estoque: erroDeEstoque(estoque),
    descricao: caracteres(descricao.trim()) > 2000 ? 'Use no máximo 2000 caracteres.' : null,
    imagem_url: erroDeImagem(imagem),
  })
}
