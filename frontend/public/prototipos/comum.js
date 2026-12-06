/* Protótipo: peças comuns às três versões (dados de exemplo, lógica de reserva, painel de tipografia). Sem back-end. */
'use strict';
(function () {
  /* ---------- fontes ---------- */
  const DISPLAY = { 'Bebas Neue': 1, 'Anton': 1, 'Oswald': 1, 'Barlow Condensed': 1, 'Big Shoulders Display': 1, 'Saira Extra Condensed': 1, 'Black Ops One': 1, 'Russo One': 1, 'Jersey 10': 1, 'Bangers': 1, 'Bitcount Grid Double': 1 };
  const CORPO = { 'Barlow': 1, 'Source Sans 3': 1, 'Inter': 1, 'Work Sans': 1, 'DM Sans': 1, 'Saira': 1, 'Share Tech': 1 };
  const QUERY = ['Barlow+Condensed:wght@600;700;800', 'Barlow:wght@400;500;700', 'Bebas+Neue', 'Source+Sans+3:wght@400;600;700', 'Anton', 'Inter:wght@400;500;700', 'Oswald:wght@500;700', 'Work+Sans:wght@400;500;700', 'Big+Shoulders+Display:wght@700;800;900', 'DM+Sans:wght@400;500;700', 'Saira+Extra+Condensed:wght@600;700;800', 'Saira:wght@400;500;700', 'Bitcount+Grid+Double', 'Black+Ops+One', 'Share+Tech', 'Russo+One', 'Jersey+10', 'Bangers'];
  const lk = document.createElement('link');
  lk.rel = 'stylesheet'; lk.href = 'https://fonts.googleapis.com/css2?' + QUERY.map((q) => 'family=' + q).join('&') + '&display=swap';
  document.head.appendChild(lk);
  const PRESETS = [
    ['Atual', 'Barlow Condensed', 'Barlow', 'Barlow Condensed'],
    ['Cartaz', 'Bebas Neue', 'Source Sans 3', 'Russo One'],
    ['Arcade', 'Jersey 10', 'Share Tech', 'Bitcount Grid Double'],
    ['Militar', 'Black Ops One', 'Share Tech', 'Russo One'],
    ['Quadrinhos', 'Bangers', 'Work Sans', 'Bangers'],
    ['Arena', 'Big Shoulders Display', 'DM Sans', 'Saira Extra Condensed'],
    ['Pesado', 'Anton', 'Inter', 'Oswald'],
    ['Transmissão', 'Russo One', 'Saira', 'Share Tech']
  ];
  const pilha = (n, tipo) => `'${n}',${tipo === 'corpo' ? 'Arial,sans-serif' : 'Impact,"Arial Narrow",sans-serif'}`;
  const TP = { t: 'Barlow Condensed', c: 'Barlow', d: 'Barlow Condensed' };
  try { Object.assign(TP, JSON.parse(localStorage.getItem('ringside-tipos') || '{}')); } catch (e) { /* ignora */ }
  function aplicaTipos(salva = true) {
    const r = document.documentElement.style;
    r.setProperty('--ft', pilha(TP.t)); r.setProperty('--fc', pilha(TP.c, 'corpo')); r.setProperty('--fd', pilha(TP.d));
    if (salva) try { localStorage.setItem('ringside-tipos', JSON.stringify(TP)); } catch (e) { /* ignora */ }
  }
  aplicaTipos(false);

  /* ---------- base compartilhada ---------- */
  const st = document.createElement('style');
  st.textContent = `
:root{--bg:#121212;--papel:#1e1e1e;--papel2:#262626;--cor:#d32f2f;--cor-texto:#ff8a80;--ouro:#ffc107;--texto:#f5f5f5;--suave:#b8b8b8;--linha:rgba(255,255,255,.16);--ok:#66bb6a;--sai:cubic-bezier(.16,1,.3,1)}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;scrollbar-color:#4a4a4a var(--bg);accent-color:var(--cor)}
body{background:var(--bg);color:var(--texto);font:16px/1.45 var(--fc);overflow-x:hidden}
button,input,select{font:inherit;color:inherit}button{cursor:pointer;background:none;border:0}
a{color:var(--cor-texto)}
:focus-visible{outline:2px solid var(--ouro);outline-offset:2px}
::selection{background:var(--ouro);color:#111}
h1,h2,h3{font-family:var(--ft);font-weight:700;font-synthesis:none;text-transform:uppercase;line-height:1;text-wrap:balance;overflow-wrap:break-word}
.fd{font-family:var(--fd);font-synthesis:none;font-variant-numeric:tabular-nums}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.pular{position:absolute;left:8px;top:-100px;background:#222;padding:12px 16px;z-index:90;border-radius:8px}.pular:focus{top:8px}
.suave{color:var(--suave)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 20px;border-radius:10px;background:var(--cor);color:#fff;font:700 1rem var(--fd);font-synthesis:none;text-decoration:none;text-align:center;border:2px solid transparent;transition:transform .18s var(--sai),filter .18s var(--sai)}
.btn.ouro{background:var(--ouro);color:#1a1a1a}.btn.sec{background:transparent;border-color:var(--cor-texto);color:var(--cor-texto)}.btn.bloco{width:100%}
.btn[disabled]{opacity:.45;cursor:not-allowed}.btn:active{transform:scale(.97)}
@media (hover:hover){.btn:hover{filter:brightness(1.12)}}
.aviso{border:1px solid rgba(255,193,7,.45);border-radius:10px;padding:10px 12px;background:rgba(255,193,7,.07)}
.aviso.ok{border-color:rgba(102,187,106,.5);background:rgba(102,187,106,.08)}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
/* painel de tipografia */
.tp-btn{position:fixed;right:12px;bottom:80px;z-index:80;width:52px;height:52px;border-radius:26px;background:var(--ouro);color:#111;font:800 1.1rem Arial,sans-serif;box-shadow:0 6px 18px rgba(0,0,0,.5)}
.tp-painel{position:fixed;right:12px;bottom:140px;z-index:80;width:min(380px,calc(100vw - 24px));max-height:calc(100vh - 170px);overflow:auto;background:#1b1b1b;border:1px solid var(--linha);border-radius:14px;padding:14px;display:grid;gap:12px;font:14px/1.4 Arial,sans-serif;box-shadow:0 12px 32px rgba(0,0,0,.6)}
.tp-painel[hidden]{display:none}
.tp-painel h2{font:800 1.05rem Arial,sans-serif;text-transform:none}
.tp-lista{display:flex;flex-wrap:wrap;gap:8px}
.tp-lista button,.tp-acoes button{min-height:44px;padding:0 14px;border-radius:22px;border:1px solid var(--linha);background:#262626;font:600 .9rem Arial,sans-serif}
.tp-lista button[aria-pressed=true]{border-color:var(--ouro);color:var(--ouro)}
.tp-painel label{display:grid;gap:4px;font-weight:700}
.tp-painel select{min-height:44px;border-radius:8px;border:1px solid #888;background:#101010;padding:0 8px}
.tp-acoes{display:flex;gap:8px;flex-wrap:wrap}
.tp-amostra{border:1px solid var(--linha);border-radius:10px;padding:10px}
.tp-amostra b{display:block;font:700 1.7rem var(--ft);text-transform:uppercase;line-height:1;font-synthesis:none}
@media (min-width:900px){.tp-btn{bottom:16px}.tp-painel{bottom:80px}}
`;
  document.head.appendChild(st);

  /* ---------- dados de exemplo ---------- */
  const SHOWS = [
    { id: 1, nome: 'Noite do Ringside', ini: new Date(2026, 11, 12, 20, 0), local: 'Ginásio Municipal', cidade: 'Chapecó', brinde: { nome: 'Caneca Ringside', restam: 30 }, titulo: 'Cinturão Ringside', lutas: [['Gaúcho de Aço', 'Doutor Caos', 'Luta pelo Cinturão Ringside'], ['Taylor Skinner', 'Corvo Negro', 'Luta de duplas'], ['Dama de Ferro', 'Relâmpago', 'Luta de abertura']] },
    { id: 2, nome: 'Noite de Verão', ini: new Date(2027, 0, 16, 20, 0), local: 'Arena Verde', cidade: 'Chapecó', lutas: [] },
    { id: 3, nome: 'Guerra no Oeste', ini: new Date(2027, 1, 20, 19, 30), local: 'Centro de Eventos', cidade: 'Maravilha', brinde: { nome: 'Pôster autografado', restam: 50 }, lutas: [['Titã do Oeste', 'Bruto Silva', 'Luta principal']] }
  ];
  const SETORES = [
    { id: 'RN', nome: 'Ringside', preco: 120, tipo: 'marcado', fil: 3, por: 6, cor: '#ffc107' },
    { id: 'CD', nome: 'Cadeira', preco: 80, tipo: 'marcado', fil: 3, por: 8, cor: '#ff8a80' },
    { id: 'AR', nome: 'Arquibancada', preco: 40, tipo: 'livre', restam: 62, max: 6, cor: '#64b5f6' },
    { id: 'CT', nome: 'Cortesia', preco: 0, tipo: 'livre', restam: 20, max: 2, cor: '#66bb6a' }
  ];
  const MES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
  const DIA = ['domingo', 'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado'];
  const hash = (s) => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
  const dinheiro = (n) => n === 0 ? 'Grátis' : n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
  const pad = (n) => String(n).padStart(2, '0');
  const hm = (d) => `${pad(d.getHours())}h${pad(d.getMinutes())}`;
  const setor = (id) => SETORES.find((s) => s.id === id);
  const show = (id) => SHOWS.find((s) => s.id === Number(id)) || SHOWS[0];
  const ocupado = (sid, aid) => hash(sid + aid) % 4 === 0;
  const assentos = (sid) => { const s = setor(sid), r = []; for (let f = 1; f <= s.fil; f++) { const l = []; for (let a = 1; a <= s.por; a++) l.push({ id: `${sid}-F${f}A${a}`, f, a }); r.push(l); } return r; };
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const contagem = (d) => { let ms = Math.max(0, d - new Date()); const dd = Math.floor(ms / 864e5); ms -= dd * 864e5; const h = Math.floor(ms / 36e5); ms -= h * 36e5; const m = Math.floor(ms / 6e4); return { d: pad(dd), h: pad(h), m: pad(m), s: pad(Math.floor((ms - m * 6e4) / 1e3)) }; };
  const prazo = (s) => new Date(s.ini.getTime() - 30 * 6e4);
  const brindeAte = (s) => new Date(s.ini.getTime() - 60 * 6e4);

  /* ---------- reserva ---------- */
  const R = { show: 1, setor: null, seats: [], qtd: 1, pag: 'pix', comprovante: false, etapa: 'lugar', codigo: null };
  const RS = {
    R, SHOWS, SETORES, MES, DIA, dinheiro, hm, pad, hash, esc, setor, show, ocupado, assentos, contagem, prazo, brindeAte,
    quantidade: () => { const s = setor(R.setor); return !s ? 0 : s.tipo === 'marcado' ? R.seats.length : R.qtd; },
    total: () => { const s = setor(R.setor); return s ? s.preco * RS.quantidade() : 0; },
    escolheSetor(id) { R.setor = id; R.seats = []; R.qtd = 1; R.pag = setor(id).preco === 0 ? 'gratis' : 'pix'; },
    toggleSeat(id) { const s = setor(R.setor); if (!s || ocupado(s.id, id)) return; const i = R.seats.indexOf(id); if (i >= 0) R.seats.splice(i, 1); else if (R.seats.length < 4) R.seats.push(id); },
    mudaQtd(d) { const s = setor(R.setor); R.qtd = Math.min(s.max || 6, Math.max(1, R.qtd + d)); },
    confirmar() { R.codigo = 'RG-' + hash(R.show + R.setor + R.seats.join() + R.qtd).toString(36).toUpperCase().slice(0, 4); R.etapa = 'voucher'; },
    zerar() { Object.assign(R, { setor: null, seats: [], qtd: 1, pag: 'pix', comprovante: false, etapa: 'lugar', codigo: null }); },
    rotuloLugares() { const s = setor(R.setor); if (!s) return ''; return s.tipo === 'marcado' ? R.seats.map((x) => x.replace(/^\w+-/, '').replace('F', 'Fila ').replace('A', ' · ')).join(', ') : `${R.qtd} ingresso${R.qtd > 1 ? 's' : ''}, sem lugar marcado`; },
    qr(texto, n = 21) {
      let h = 2166136261; for (const c of texto) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
      const rnd = () => { h ^= h << 13; h >>>= 0; h ^= h >>> 17; h ^= h << 5; h >>>= 0; return h / 4294967296; };
      let r = '';
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
        const fx = x < 7 ? x : x >= n - 7 ? x - (n - 7) : -1, fy = y < 7 ? y : y >= n - 7 ? y - (n - 7) : -1;
        const canto = fx >= 0 && fy >= 0 && !(x >= n - 7 && y >= n - 7);
        const on = canto ? (fx === 0 || fx === 6 || fy === 0 || fy === 6 || (fx >= 2 && fx <= 4 && fy >= 2 && fy <= 4)) : rnd() > .52;
        if (on) r += `<rect x="${x}" y="${y}" width="1" height="1"/>`;
      }
      return `<svg viewBox="-1 -1 ${n + 2} ${n + 2}" role="img" aria-label="QR code de exemplo" shape-rendering="crispEdges" fill="#000" style="background:#fff;border-radius:6px;display:block;width:100%;height:100%">${r}</svg>`;
    },
    ICONES: {
      inicio: '<path d="M3 11l9-8 9 8M5 10v10h14V10"/>',
      agenda: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
      reservar: '<path d="M3 9a2 2 0 0 0 0 6v3h18v-3a2 2 0 0 1 0-6V6H3z"/><path d="M14 6v12" stroke-dasharray="2 3"/>',
      ingressos: '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3"/>',
      menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
      fechar: '<path d="M6 6l12 12M18 6L6 18"/>',
      presente: '<rect x="3" y="8" width="18" height="4"/><path d="M12 8v13M5 12v9h14v-9M8 8a2.5 2.5 0 0 1 0-5c3 0 4 5 4 5s1-5 4-5a2.5 2.5 0 0 1 0 5"/>',
      pino: '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
      clipe: '<path d="M20 11l-8.5 8.5a5 5 0 0 1-7-7L13 4a3.3 3.3 0 0 1 5 5l-8.5 8.5a1.7 1.7 0 0 1-2.5-2.5L14 8"/>'
    },
    ico(n, w = 24) { return `<svg viewBox="0 0 24 24" width="${w}" height="${w}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:0 0 ${w}px">${RS.ICONES[n]}</svg>`; },
    tick(fn) { clearInterval(RS._t); fn(); RS._t = setInterval(fn, 1000); },
    /* roteador por #hash: rotas = { nome: (partes) => html }, aoRender(nome) */
    rotas(tabela, aoRender) {
      let atual = null;
      const go = () => {
        const partes = location.hash.replace(/^#\/?/, '').split('/'), nome = partes[0] || 'inicio';
        const f = tabela[nome] || tabela.inicio, c = document.getElementById('conteudo');
        c.innerHTML = f(partes.slice(1));
        if (aoRender) aoRender(tabela[nome] ? nome : 'inicio', partes.slice(1));
        if (atual !== nome) { atual = nome; window.scrollTo(0, 0); c.focus({ preventScroll: true }); }
      };
      RS.render = go;
      window.addEventListener('hashchange', go);
      go();
    }
  };
  window.RS = RS;

  /* ---------- painel de tipografia ---------- */
  function montaPainel() {
    const opt = (grupo, sel) => Object.keys(grupo).map((n) => `<option${n === sel ? ' selected' : ''}>${n}</option>`).join('');
    const todos = Object.assign({}, DISPLAY, CORPO);
    const b = document.createElement('button');
    b.className = 'tp-btn'; b.type = 'button'; b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-controls', 'tp-painel'); b.setAttribute('aria-label', 'Escolher tipografia'); b.textContent = 'Aa';
    const p = document.createElement('div');
    p.id = 'tp-painel'; p.className = 'tp-painel'; p.hidden = true; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', 'Tipografia');
    const desenha = () => {
      p.innerHTML = `<h2>Tipografia</h2><div class="tp-lista" role="group" aria-label="Combinações prontas">${PRESETS.map((x) => `<button type="button" data-p="${x[0]}" aria-pressed="${x[1] === TP.t && x[2] === TP.c && x[3] === TP.d}">${x[0]}</button>`).join('')}</div>
      <label>Títulos<select data-s="t">${opt(Object.assign({}, DISPLAY, CORPO), TP.t)}</select></label>
      <label>Texto<select data-s="c">${opt(Object.assign({}, CORPO, DISPLAY), TP.c)}</select></label>
      <label>Detalhes (números, datas, botões)<select data-s="d">${opt(todos, TP.d)}</select></label>
      <div class="tp-acoes"><button type="button" data-a="misturar">Misturar</button><button type="button" data-a="restaurar">Restaurar</button><button type="button" data-a="fechar">Fechar</button></div>
      <div class="tp-amostra" aria-hidden="true"><b>Noite do Ringside</b><span class="fd" style="font-size:1.2rem">12 DEZ · 20h00</span><br><span>Escolha seu lugar e retire no show.</span></div>`;
    };
    desenha();
    const sorteia = (g) => { const k = Object.keys(g); return k[Math.floor(Math.random() * k.length)]; };
    const fecha = () => { p.hidden = true; b.setAttribute('aria-expanded', 'false'); b.focus(); };
    b.addEventListener('click', () => { p.hidden = !p.hidden; b.setAttribute('aria-expanded', String(!p.hidden)); if (!p.hidden) p.querySelector('button').focus(); });
    p.addEventListener('click', (e) => {
      const t = e.target.closest('button'); if (!t) return;
      if (t.dataset.p) { const x = PRESETS.find((y) => y[0] === t.dataset.p); Object.assign(TP, { t: x[1], c: x[2], d: x[3] }); }
      else if (t.dataset.a === 'misturar') Object.assign(TP, { t: sorteia(DISPLAY), c: sorteia(CORPO), d: sorteia(DISPLAY) });
      else if (t.dataset.a === 'restaurar') Object.assign(TP, { t: PRESETS[0][1], c: PRESETS[0][2], d: PRESETS[0][3] });
      else if (t.dataset.a === 'fechar') return fecha();
      else return;
      aplicaTipos(); desenha(); const novo = t.dataset.p ? p.querySelector(`[data-p="${t.dataset.p}"]`) : p.querySelector(`[data-a="${t.dataset.a}"]`); if (novo) novo.focus();
    });
    p.addEventListener('change', (e) => { const s = e.target.closest('select'); if (!s) return; TP[s.dataset.s] = s.value; aplicaTipos(); const foco = s.dataset.s; desenha(); p.querySelector(`[data-s="${foco}"]`).focus(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !p.hidden) fecha(); });
    document.body.append(p, b);
  }
  document.addEventListener('DOMContentLoaded', montaPainel);
})();
