// Textos e regras de pedido e de perfil. A API continua sendo quem decide.

export const STATUS_ROTULO = {
  aguardando_pagamento: 'Aguardando pagamento',
  pago: 'Pago',
  enviado: 'Enviado',
  entregue: 'Entregue',
  cancelado: 'Cancelado',
}

export const STATUS_COR = {
  aguardando_pagamento: 'warning',
  pago: 'info',
  enviado: 'info',
  entregue: 'success',
  cancelado: 'default',
}

// Rótulo do botão que leva o pedido a cada status (tela do administrador).
export const ACAO_STATUS = {
  pago: 'Marcar como pago',
  enviado: 'Marcar como enviado',
  entregue: 'Marcar como entregue',
  cancelado: 'Cancelar pedido',
}

export function formatarData(iso) {
  return new Date(iso).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })
}

const caracteres = (texto) => [...texto].length
const bytes = (texto) => new TextEncoder().encode(texto).length

export function validarPerfil({ nome }) {
  const tamanho = caracteres(nome.trim())
  return tamanho < 2 || tamanho > 120 ? { nome: 'Informe um nome com 2 a 120 caracteres.' } : {}
}

export function validarTrocaSenha({ senhaAtual, senhaNova, confirmacao }) {
  const erros = {}
  if (!senhaAtual) erros.senhaAtual = 'Informe sua senha atual.'
  if (!senhaNova) erros.senhaNova = 'Crie uma nova senha.'
  else if (caracteres(senhaNova) < 8) erros.senhaNova = 'Use pelo menos 8 caracteres.'
  else if (caracteres(senhaNova) > 72) erros.senhaNova = 'Use no máximo 72 caracteres.'
  else if (bytes(senhaNova) > 72) erros.senhaNova = 'Senha longa demais: letras acentuadas contam em dobro.'
  else if (senhaNova === senhaAtual) erros.senhaNova = 'A nova senha deve ser diferente da atual.'
  if (confirmacao !== senhaNova) erros.confirmacao = 'As senhas precisam ser iguais.'
  return erros
}
