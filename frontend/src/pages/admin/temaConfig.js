// O que muda de uma entidade do tema para outra nas telas do administrador.
// Cada campo: nome (igual ao da API), rótulo e tipo (texto, longo, url, escolha ou datahora).
import {
  ALINHAMENTO_ROTULO, DIVISAO_ROTULO, deCampoDataHora, formatarDataHora, nomesDosCampeoes, paraCampoDataHora,
  validarCinturao, validarEvento, validarFaccao, validarLutador,
} from '../../validacao/tema'

const opcoesDe = (rotulos) => Object.entries(rotulos).map(([valor, rotulo]) => ({ valor, rotulo }))
const opcional = (texto) => texto.trim() || null

export const TEMA = {
  lutadores: {
    plural: 'Lutadores', singular: 'lutador', novo: 'Novo lutador', salvo: 'Lutador salvo.',
    desativado: 'Lutador desativado.', reativado: 'Lutador reativado.', conflitoEm: 'nome_ringue',
    nome: (r) => r.nome_ringue,
    resumo: (r) => `${ALINHAMENTO_ROTULO[r.alinhamento]}${r.faccao ? ` · ${r.faccao.nome}` : ''}`,
    validar: validarLutador,
    campos: [
      { nome: 'nome_ringue', rotulo: 'Nome de ringue', tipo: 'texto' },
      { nome: 'alinhamento', rotulo: 'Alinhamento', tipo: 'escolha', opcoes: () => opcoesDe(ALINHAMENTO_ROTULO) },
      {
        nome: 'faccao_id', rotulo: 'Facção (opcional)', tipo: 'escolha', opcional: true, lista: '/admin/faccoes',
        // Só entra em facção ativa; a atual continua na lista para não se perder na edição.
        opcoes: (faccoes, registro) => faccoes
          .filter((f) => f.ativo || f.id === registro?.faccao?.id)
          .map((f) => ({ valor: f.id, rotulo: f.ativo ? f.nome : `${f.nome} (inativa)` })),
      },
      { nome: 'bio', rotulo: 'Biografia (opcional)', tipo: 'longo' },
      { nome: 'foto_url', rotulo: 'Endereço da foto (opcional)', tipo: 'url' },
    ],
    valores: (r) => ({
      nome_ringue: r?.nome_ringue ?? '', alinhamento: r?.alinhamento ?? '', faccao_id: r?.faccao?.id ?? '',
      bio: r?.bio ?? '', foto_url: r?.foto_url ?? '', ativo: r?.ativo ?? true,
    }),
    corpo: (v) => ({
      nome_ringue: v.nome_ringue.trim(), alinhamento: v.alinhamento, faccao_id: v.faccao_id || null,
      bio: opcional(v.bio), foto_url: opcional(v.foto_url), ativo: v.ativo,
    }),
  },

  faccoes: {
    plural: 'Facções', singular: 'facção', feminino: true, novo: 'Nova facção', salvo: 'Facção salva.',
    desativado: 'Facção desativada.', reativado: 'Facção reativada.', conflitoEm: 'nome',
    nome: (r) => r.nome,
    resumo: (r) => `${r.total_membros} ${r.total_membros === 1 ? 'membro ativo' : 'membros ativos'}`,
    validar: validarFaccao,
    campos: [
      { nome: 'nome', rotulo: 'Nome', tipo: 'texto' },
      { nome: 'descricao', rotulo: 'Descrição (opcional)', tipo: 'longo' },
      { nome: 'logo_url', rotulo: 'Endereço do logo (opcional)', tipo: 'url' },
    ],
    valores: (r) => ({
      nome: r?.nome ?? '', descricao: r?.descricao ?? '', logo_url: r?.logo_url ?? '', ativo: r?.ativo ?? true,
    }),
    corpo: (v) => ({
      nome: v.nome.trim(), descricao: opcional(v.descricao), logo_url: opcional(v.logo_url), ativo: v.ativo,
    }),
  },

  cinturoes: {
    plural: 'Cinturões', singular: 'cinturão', novo: 'Novo cinturão', salvo: 'Cinturão salvo.',
    desativado: 'Cinturão desativado.', reativado: 'Cinturão reativado.',
    nome: (r) => r.nome,
    resumo: (r) => [
      DIVISAO_ROTULO[r.divisao], nomesDosCampeoes(r.campeao_atual),
      r.campeao_interino && `interino: ${nomesDosCampeoes(r.campeao_interino)}`,
    ].filter(Boolean).join(' · '),
    validar: validarCinturao,
    campos: [
      { nome: 'nome', rotulo: 'Nome', tipo: 'texto' },
      { nome: 'divisao', rotulo: 'Divisão', tipo: 'escolha', opcoes: () => opcoesDe(DIVISAO_ROTULO) },
      { nome: 'descricao', rotulo: 'Descrição (opcional)', tipo: 'longo' },
      { nome: 'imagem_url', rotulo: 'Endereço da imagem (opcional)', tipo: 'url' },
    ],
    valores: (r) => ({
      nome: r?.nome ?? '', divisao: r?.divisao ?? '', descricao: r?.descricao ?? '',
      imagem_url: r?.imagem_url ?? '', ativo: r?.ativo ?? true,
    }),
    corpo: (v) => ({
      nome: v.nome.trim(), divisao: v.divisao, descricao: opcional(v.descricao),
      imagem_url: opcional(v.imagem_url), ativo: v.ativo,
    }),
  },

  eventos: {
    plural: 'Eventos', singular: 'evento', novo: 'Novo evento', salvo: 'Evento salvo.',
    desativado: 'Evento desativado.', reativado: 'Evento reativado.',
    nome: (r) => r.nome,
    resumo: (r) => `${formatarDataHora(r.data_hora)} · ${r.local}`,
    validar: validarEvento,
    campos: [
      { nome: 'nome', rotulo: 'Nome', tipo: 'texto' },
      { nome: 'data_hora', rotulo: 'Data e horário (Brasília)', tipo: 'datahora' },
      { nome: 'local', rotulo: 'Local', tipo: 'texto' },
      { nome: 'descricao', rotulo: 'Descrição (opcional)', tipo: 'longo' },
    ],
    valores: (r) => ({
      nome: r?.nome ?? '', data_hora: paraCampoDataHora(r?.data_hora), local: r?.local ?? '',
      descricao: r?.descricao ?? '', ativo: r?.ativo ?? true,
    }),
    corpo: (v) => ({
      nome: v.nome.trim(), data_hora: deCampoDataHora(v.data_hora), local: v.local.trim(),
      descricao: opcional(v.descricao), ativo: v.ativo,
    }),
  },
}
