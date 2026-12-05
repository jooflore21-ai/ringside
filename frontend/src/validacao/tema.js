// Textos e regras do tema (lutadores, facções, cinturões e eventos). A API continua sendo quem decide.

export const ALINHAMENTO_ROTULO = { face: 'Face (mocinho)', heel: 'Heel (vilão)' }
export const DIVISAO_ROTULO = { simples: 'Simples', duplas: 'Duplas' }
export const TIPO_LUTA_ROTULO = { simples: 'Simples', duplas: 'Duplas', triple_threat: 'Triple threat' }
export const PARTICIPANTES_POR_TIPO = { simples: 2, duplas: 4, triple_threat: 3 }
export const MAXIMO_DE_LUTAS = 15

// Os horários são sempre os de Brasília, onde quer que a pessoa esteja (NFR-005).
const FUSO = 'America/Sao_Paulo'

export function formatarDataHora(iso) {
  return new Date(iso).toLocaleString('pt-BR', { timeZone: FUSO, dateStyle: 'long', timeStyle: 'short' })
}

export function formatarDia(iso) {
  return new Date(iso).toLocaleDateString('pt-BR', { timeZone: FUSO })
}

// "2026-12-12T23:00:00Z" vira "2026-12-12T20:00", o formato do campo datetime-local.
export function paraCampoDataHora(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleString('sv-SE', { timeZone: FUSO }).slice(0, 16).replace(' ', 'T')
}

// O valor do campo é horário de Brasília. Até 2019 havia horário de verão (-02:00): vale o
// deslocamento que, naquela data, devolve exatamente o horário digitado.
export function deCampoDataHora(valor) {
  const opcoes = ['-03:00', '-02:00'].map((fuso) => `${valor}:00${fuso}`)
  return opcoes.find((iso) => paraCampoDataHora(iso) === valor) ?? opcoes[0]
}

export function periodo({ inicio, fim }) {
  return fim ? `${formatarDia(inicio)} a ${formatarDia(fim)}` : `desde ${formatarDia(inicio)}`
}

// O que dizer de um reinado depois do período: interino, unificação, campeão atual.
export function situacaoDoReinado({ fim, interino, unificado_em: unificadoEm }) {
  if (interino && !unificadoEm) return fim ? 'interino' : 'campeão interino'
  return [
    unificadoEm && `indiscutível desde ${formatarDia(unificadoEm)}`,
    !fim && 'campeão atual',
  ].filter(Boolean).join(' · ')
}

export function descricaoDoReinado(reinado) {
  return [periodo(reinado), situacaoDoReinado(reinado)].filter(Boolean).join(' · ')
}

export function nomesDosCampeoes(reinado) {
  if (!reinado) return 'Título vago'
  const nomes = reinado.campeoes.map((c) => c.nome_ringue).join(' e ')
  return reinado.faccao ? `${reinado.faccao.nome} (${nomes})` : nomes
}

const caracteres = (texto) => [...texto].length
const comProblema = (erros) => Object.fromEntries(Object.entries(erros).filter(([, mensagem]) => mensagem))

function tamanho(texto, minimo, maximo) {
  const n = caracteres(texto.trim())
  return n < minimo || n > maximo ? `Informe de ${minimo} a ${maximo} caracteres.` : null
}

const longa = (texto) => (caracteres(texto.trim()) > 2000 ? 'Use no máximo 2000 caracteres.' : null)

function endereco(texto) {
  const valor = texto.trim()
  if (!valor) return null
  if (caracteres(valor) > 500) return 'Use no máximo 500 caracteres.'
  try {
    const { protocol } = new URL(valor)
    if (protocol === 'http:' || protocol === 'https:') return null
  } catch { /* cai na mensagem abaixo */ }
  return 'Informe um endereço que comece com http:// ou https://.'
}

export const validarLutador = (v) => comProblema({
  nome_ringue: tamanho(v.nome_ringue, 2, 100),
  alinhamento: v.alinhamento ? null : 'Escolha o alinhamento.',
  bio: longa(v.bio),
  foto_url: endereco(v.foto_url),
})

export const validarFaccao = (v) => comProblema({
  nome: tamanho(v.nome, 2, 100), descricao: longa(v.descricao), logo_url: endereco(v.logo_url),
})

export const validarCinturao = (v) => comProblema({
  nome: tamanho(v.nome, 2, 100),
  divisao: v.divisao ? null : 'Escolha a divisão.',
  descricao: longa(v.descricao),
  imagem_url: endereco(v.imagem_url),
})

export const validarEvento = (v) => comProblema({
  nome: tamanho(v.nome, 2, 150),
  data_hora: v.data_hora ? null : 'Informe a data e o horário.',
  local: tamanho(v.local, 2, 150),
  descricao: longa(v.descricao),
})
