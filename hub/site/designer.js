/* The system designer: one drawing you can change, and every other design around it. */
(() => {
  const E = ENGINE, root = $('#designer'); if (!root) return;
  const money = v => { const a = Math.abs(v), t = a >= 1e6 ? (a / 1e6).toFixed(2) + 'M' : a >= 1e4 ? Math.round(a / 1e3) + 'k' : a >= 1e3 ? (a / 1e3).toFixed(1) + 'k' : a >= 10 || !a ? Math.round(a) : a.toFixed(2); return (v < 0 ? '-$' : '$') + t; };
  const num = v => Math.round(v).toLocaleString('en'), few = v => v < 10 ? +v.toFixed(1) : num(v), k = v => v >= 1000 ? (v / 1000).toFixed(v < 10000 ? 1 : 0) + 'k' : String(Math.round(v));
  const D = E.DECISIONS, q = s => $(s, root);
  const own = { name: 'Your prices', write: 1.25, s: ['Small model', [.1, .01, .5]], m: ['Medium model', [1, .1, 5]], l: ['Large model', [3, .3, 15]] };
  const st = { sys: 'support', vendor: 'claude', S: null, d: { ...E.FIRST }, x: 'bill', y: 'right', lim: {}, all: [], before: null };
  const models = () => st.vendor === 'own' ? own : E.VENDORS[st.vendor];
  const CAUSE = { unusual: ['Unusual cases it can\'t handle', 'flow'], broad: ['Too broad for one context', 'flow'], passage: ['The right passage never arrived', 'retrieval'], forgot: ['Facts lost from the history', 'context'], wander: ['The agent took a wrong turn', 'flow'], handoff: ['Lost between agents', 'flow'], model: ['The model got it wrong', 'model'], release: ['Bad releases', 'release'] };

  function load(sys) {
    st.sys = sys; st.S = JSON.parse(JSON.stringify(E.SYSTEMS[sys])); st.d = { ...E.FIRST }; st.before = null;
    if (!st.S.acts) st.d.actions = 'bare';
    $$('[data-in]', root).forEach(i => { const [a, b] = i.dataset.in.split('.'), v = b ? st.S[a][b] : st.S[a]; i.value = +(v * (i.dataset.pct ? 100 : 1)).toFixed(3); });
    fresh(true);
  }
  function fresh(reset) {
    st.all = E.every(st.S, st.vendor, models()); st.start = E.run(st.S, { ...E.FIRST, actions: st.S.acts ? E.FIRST.actions : 'bare' }, st.vendor, models());
    if (reset) { st.lim = { right: 0, bill: Infinity, harm: st.S.acts ? Math.ceil(st.start.harm / 4) : Infinity, wait: 15 }; $$('[data-lim]', root).forEach(i => { const v = st.lim[i.dataset.lim]; i.value = Number.isFinite(v) ? v : ''; }); }
    paint();
  }
  const now = () => E.run(st.S, st.d, st.vendor, models());
  const same = (a, b) => E.keys.every(x => a[x] === b[x]);
  const named = o => { const V = models(); return o === 'cascade' ? `${V.s[0]}, then ${V.l[0]} if a check fails` : V[o][0]; };
  const short = (o, d) => o === 'model' ? named(d[o]) : D[o].options[d[o]];
  const diff = (a, b) => E.keys.filter(x => a[x] !== b[x]);
  function set(change) { const old = { ...st.d }; st.before = now(); Object.assign(st.d, change); paint(diff(old, st.d)); }

  /* the numbers on top */
  function numbers(r) {
    const rows = [['total', 'All-in cost a month', money(r.total), -1, money], ['bill', 'of which the model bill', money(r.bill), -1, money], ['right', 'Tasks done right', r.right.toFixed(1) + '%', 1, v => v.toFixed(1) + ' pts'], ['harm', 'Harmful actions a month', few(r.harm), -1, few], ['wait', 'Seconds per reply', r.wait.toFixed(1), -1, v => v.toFixed(1) + ' s']];
    q('.d-nums').replaceChildren(...rows.map(([key, label, v, dir, f]) => {
      const was = st.before ? r[key] - st.before[key] : 0, shown = was && f(Math.abs(was)), zero = !shown || /^[$]?0(\.0+)?( pts| s)?$/.test(shown);
      return el('div', { class: key }, el('dt', {}, label), el('dd', {}, v), el('span', { class: zero ? '' : was * dir > 0 ? 'good' : 'bad' }, zero ? '' : `${was > 0 ? 'up' : 'down'} ${shown}`));
    }));
  }

  /* the drawing */
  const pill = (t, c = '') => el('span', { class: 'n ' + c }, t);
  function inside(key, r) {
    const V = models(), d = st.d, S = st.S, tok = E.RAG[d.retrieval];
    if (key === 'flow') return {
      workflow: [[pill('Step 1', 'code'), pill('2', 'code'), pill('3', 'code'), pill('Done', 'code')], `Code runs the steps. ${Math.round(S.unusual * 100)}% of cases don't fit them.`],
      hybrid: [[pill('Router'), pill('Workflow', 'code'), pill('Agent', 'ai')], `${100 - Math.round(S.unusual * 100)}% follow the steps in code. An agent takes the rest.`],
      agent: [[pill('Plan', 'ai'), pill('Act', 'ai'), pill('Check', 'ai'), pill('Repeat', 'ai')], `The model picks every step, about ${Math.round(S.turns * 1.5)} calls per task.`],
      team: [[pill('Lead', 'ai'), pill('Worker', 'ai'), pill('Worker', 'ai'), pill('Worker', 'ai')], `Three workers side by side. ${num(r.why.handoff)} tasks a month get lost in handoffs.`] }[d.flow];
    if (key === 'model') return d.model === 'cascade' ? [[pill(V.s[0], 'ai'), pill('Check', 'code'), pill(V.l[0], 'ai')], `${Math.round(r.up * 100)}% of tasks move up. ${Math.round(S.checkable * 100)}% can be checked by code, a model judges the rest.`] : [[pill(V[d.model][0], 'ai')], `$${V[d.model][1][0]} in and $${V[d.model][1][2]} out per million tokens. ${money(r.per)} per task.`];
    if (key === 'context') return [[pill(d.context === 'facts' ? 'Case facts' : 'History'), ...(d.context === 'facts' ? [pill('Recent turns')] : [])], S.turns <= 10 ? `No effect here: ${S.turns} turns fit anyway. Largest prompt ${k(r.peak)} tokens.` : `${num(r.why.forgot)} tasks fail on a forgotten fact. Largest prompt ${k(r.peak)} tokens.`];
    if (key === 'retrieval') return d.retrieval === 'none' ? [[pill('Nothing')], `${Math.round(S.docNeed * 100)}% of tasks need ${S.docs.toLowerCase()}.`] : d.retrieval === 'whole' ? [[pill(S.docs)], `${k(S.corpus)} tokens go along with every call, from cache.`] : [[pill('Search'), pill('Index')], `Finds ${(tok[0] * 100).toFixed(0)}% of needed passages and adds ${k(tok[1])} tokens. Measured.`];
    if (key === 'actions') return !S.acts ? [[pill('Read only')], 'This system can\'t change anything.'] : [[...(d.actions === 'check' || d.actions === 'person' ? [pill('Check', 'code')] : []), ...(d.actions === 'bare' ? [] : [pill('Key', 'code')]), ...(d.actions === 'person' ? [pill('Person')] : []), pill('Call')], `${few(r.twice)} done twice and ${few(r.wrong)} wrong, of ${num(S.volume * S.acts)} a month.`];
    if (key === 'guard') { const n = S.volume * S.hostile; return [[...(d.guard === 'prompt' ? [pill('Rule', 'ai')] : d.guard === 'filter' ? [pill('Filter', 'ai')] : [pill('Reader', 'ai'), pill('Limits', 'code')])], `${few(n * { prompt: .9, filter: .63, split: .0135 }[d.guard])} of ${few(n)} attacks a month get past it.${d.guard === 'prompt' ? '' : ` ${num(S.volume * { filter: .03, split: .069 }[d.guard])} honest tasks go to a person.`}`]; }
    return [[...(d.release === 'direct' ? [pill('100%')] : d.release === 'canary' ? [pill('10%'), pill('100%'), pill('Switch back', 'code')] : [pill('100%'), pill('Switch back', 'code')])], `A bad release spoils about ${num(r.why.release)} tasks.`];
  }
  const zones = {};
  function board(r, changed = []) {
    const lost = {}; for (const [c, n] of Object.entries(r.why)) lost[CAUSE[c][1]] = (lost[CAUSE[c][1]] || 0) + n * st.S.fail;
    lost.actions = (r.twice + r.wrong) * st.S.incident; lost.guard = r.hostile * st.S.incident;
    const worst = Object.entries(lost).sort((a, b) => b[1] - a[1])[0][0];
    for (const key of E.keys) {
      const z = zones[key], [nodes, text] = inside(key, r), sel = $('select', z);
      sel.value = st.d[key]; sel.disabled = key === 'actions' && !st.S.acts;
      if (key === 'model') [...sel.options].forEach(o => { o.textContent = named(o.value); });
      [...sel.options].forEach(o => { o.disabled = key === 'retrieval' && o.value === 'whole' && st.S.corpus > 900000; });
      $('.nodes', z).replaceChildren(...nodes); $('.say', z).textContent = text;
      z.classList.toggle('worst', key === worst); $('.flag', z).textContent = key === worst ? `Costs you most: ${money(lost[key])}` : '';
      if (changed.includes(key)) { z.classList.remove('hit'); void z.offsetWidth; z.classList.add('hit'); }
    }
    q('[data-end=source] b').textContent = st.S.source; q('[data-end=source] span').textContent = `${num(st.S.volume)} a month`;
    q('[data-end=system] b').textContent = st.S.system || 'Answer'; q('[data-end=system] span').textContent = st.S.acts ? `${num(st.S.volume * st.S.acts)} actions` : 'to the person';
    wires();
  }
  function wires() {
    const svg = q('.wires'), b = q('.board'), box = b.getBoundingClientRect(); if (!box.width) return;
    svg.setAttribute('viewBox', `0 0 ${box.width} ${box.height}`);
    const at = n => { const e = n === 'source' || n === 'system' ? q(`[data-end=${n}]`) : zones[n], c = e.getBoundingClientRect(); return { l: c.left - box.left, r: c.right - box.left, t: c.top - box.top, b: c.bottom - box.top, x: (c.left + c.right) / 2 - box.left, y: (c.top + c.bottom) / 2 - box.top }; };
    const line = (a, b, cls = '') => {
      const A = at(a), B = at(b); let p;
      if (A.r <= B.l + 1) p = [[A.r, A.y], [B.l, A.y >= B.t && A.y <= B.b ? A.y : B.y]];
      else if (A.b <= B.t + 1) { const x = Math.min(Math.max((Math.max(A.l, B.l) + Math.min(A.r, B.r)) / 2, B.l + 16), B.r - 16); p = [[x, A.b], [x, B.t]]; }
      else if (B.b <= A.t + 1) { const x = Math.min(Math.max((Math.max(A.l, B.l) + Math.min(A.r, B.r)) / 2, A.l + 16), A.r - 16); p = [[x, A.t], [x, B.b]]; }
      else return null;
      const over = Math.min(A.r, B.r) - Math.max(A.l, B.l) > 30;   // boxes that don't overlap get a line with two corners
      if (!over && (A.b <= B.t + 1 || B.b <= A.t + 1)) { const up = B.b <= A.t + 1, ax = A.x, bx = A.x < B.x ? B.l + (B.r - B.l) * .3 : B.r - (B.r - B.l) * .3, y0 = up ? A.t : A.b, y1 = up ? B.b : B.t, m = (y0 + y1) / 2; p = [[ax, y0], [ax, m], [bx, m], [bx, y1]]; }
      return el('svg:path', { d: 'M' + p.map(v => v.map(n => n.toFixed(1)).join(',')).join('L'), class: cls, 'marker-end': 'url(#tip)', ...(cls === 'both' ? { 'marker-start': 'url(#tip)' } : {}) });
    };
    const defs = svg.querySelector('defs');
    svg.replaceChildren(defs, ...[line('source', 'guard'), line('guard', 'flow'), line('flow', 'actions'), line('actions', 'system'), line('flow', 'model', 'both'), line('context', 'flow', 'both'), line('retrieval', 'flow'), line('release', 'guard', 'dash')].filter(Boolean));
  }

  /* where the money goes, and what to change */
  function costs(r) {
    const rows = [['Model bill', r.bill, '', 'model'], ['People who review and unblock', r.review, '', 'actions'], ['Actions done twice', r.twice * st.S.incident, `${few(r.twice)} a month`, 'actions'], ['Wrong actions', r.wrong * st.S.incident, `${few(r.wrong)} a month`, 'actions'], ['Attacks that worked', r.hostile * st.S.incident, `${few(r.hostile)} a month`, 'guard'], ...Object.entries(r.why).map(([c, n]) => [CAUSE[c][0], n * st.S.fail, `${num(n)} tasks`, CAUSE[c][1]])].filter(x => x[1] >= r.total * .004).sort((a, b) => b[1] - a[1]);
    q('.d-costs').replaceChildren(...rows.map(([t, v, n]) => el('li', {}, el('span', {}, t, el('small', {}, n)), el('i', { style: `width:${Math.max(1, v / rows[0][1] * 100)}%`, class: t === 'Model bill' ? 'bill' : '' }), el('b', {}, money(v)))));
  }
  function advice(r) {
    const tries = [];
    for (const key of E.keys) for (const o of Object.keys(D[key].options)) if (o !== st.d[key] && !(key === 'actions' && !st.S.acts)) { const x = E.run(st.S, { ...st.d, [key]: o }, st.vendor, models()); if (x) tries.push({ key, o, x, save: r.total - x.total }); }
    const seen = new Set(), best = tries.sort((a, b) => b.save - a.save).filter(t => t.save > r.total * .005 && !seen.has(t.key) && seen.add(t.key)).slice(0, 3);
    const li = best.map(t => { const b = el('button', { type: 'button', onclick: () => set({ [t.key]: t.o }) }, 'Switch'), bits = []; const dr = t.x.right - r.right, dh = r.harm - t.x.harm, dw = t.x.wait - r.wait; if (Math.abs(dr) >= .1) bits.push(`${dr > 0 ? '+' : ''}${dr.toFixed(1)} points right`); if (Math.abs(dh) >= .5) bits.push(`${few(Math.abs(dh))} ${dh > 0 ? 'fewer' : 'more'} harmful actions`); if (Math.abs(dw) >= .3) bits.push(`${Math.abs(dw).toFixed(1)} s ${dw > 0 ? 'slower' : 'faster'}`); return el('li', {}, el('div', {}, el('b', {}, `${D[t.key].name}: ${t.key === 'model' ? named(t.o) : D[t.key].options[t.o].toLowerCase()}`), el('span', {}, `Saves ${money(t.save)} a month. ${bits.join(', ')}.`.replace('. .', '.'))), b); });
    q('.d-next').replaceChildren(...(li.length ? li : [el('li', { class: 'done' }, 'No single change makes this design cheaper. What\'s left is the price of the work itself, or of your limits.')]));
  }

  /* every design */
  const AX = { bill: ['Model bill a month', money, true], total: ['All-in cost a month', money, true], right: ['Tasks done right, %', v => v.toFixed(0) + '%', false], harm: ['Harmful actions a month', few, true], wait: ['Seconds per reply', v => v.toFixed(0), false] };
  let dots = [], hover = null;
  function plot() {
    const c = q('canvas'), W = c.clientWidth, H = c.clientHeight, dpr = devicePixelRatio || 1; if (!W) return;
    c.width = W * dpr; c.height = H * dpr; const g = c.getContext('2d'); g.scale(dpr, dpr);
    const css = getComputedStyle(document.documentElement), col = n => css.getPropertyValue(n).trim(), { x, y } = st, L = 62, R = 18, T = 34, B = 52;
    const scale = (key, lo, hi) => { const log = AX[key][2], f = v => log ? Math.log10(Math.max(v, .5)) : v, v = st.all.map(p => p.r[key]); let a = Math.min(...v), b = Math.max(...v); if (f(a) === f(b)) { a -= .5; b += .5; } const F = t => lo + (f(t) - f(a)) / (f(b) - f(a)) * (hi - lo); F.a = a; F.b = b; F.log = log; return F; };
    const X = scale(x, L + 6, W - R - 6), Y = scale(y, H - B - 6, T + 6);
    const ticks = F => { const o = []; if (F.log) { const span = Math.log10(Math.max(F.b, .5) / Math.max(F.a, .5)); for (let e = Math.floor(Math.log10(Math.max(F.a, .5))); e <= Math.log10(F.b) + 1; e++) for (const m of span < 1.4 ? [1, 2, 5] : span < 2.6 ? [1, 3] : [1]) { const v = m * 10 ** e; if (v >= F.a * .98 && v <= F.b * 1.02) o.push(v); } } else { const raw = (F.b - F.a) / 4, p = 10 ** Math.floor(Math.log10(raw)), s = [1, 2, 5, 10].map(m => m * p).find(v => v >= raw); for (let v = Math.ceil(F.a / s) * s; v <= F.b; v += s) o.push(v); } return o; };
    g.font = '14px Archivo, sans-serif'; g.strokeStyle = col('--line'); g.fillStyle = col('--soft'); g.lineWidth = 1;
    for (const v of ticks(X)) { g.beginPath(); g.moveTo(X(v), T); g.lineTo(X(v), H - B); g.stroke(); g.textAlign = 'center'; g.fillText(AX[x][1](v), X(v), H - B + 20); }
    for (const v of ticks(Y)) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(W - R, Y(v)); g.stroke(); g.textAlign = 'right'; g.fillText(AX[y][1](v), L - 8, Y(v) + 5); }
    g.fillStyle = col('--bone'); g.textAlign = 'left'; g.fillText(AX[y][0], L, 16); g.textAlign = 'right'; g.fillText(AX[x][0], W - R, H - 8);
    const ok = st.all.filter(p => E.fits(p.r, st.lim)), okSet = new Set(ok), front = E.frontier(ok, x, y);
    dots = st.all.map(p => ({ p, x: X(p.r[x]), y: Y(p.r[y]), ok: okSet.has(p) }));
    g.fillStyle = col('--ash'); for (const o of dots) { g.globalAlpha = o.ok ? .55 : .09; g.beginPath(); g.arc(o.x, o.y, o.ok ? 2.2 : 1.6, 0, 7); g.fill(); } g.globalAlpha = 1;
    const line = [...front].sort((a, b) => a.r[x] - b.r[x]); g.strokeStyle = g.fillStyle = col('--ember'); g.lineWidth = 2.5; g.beginPath(); line.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](X(p.r[x]), Y(p.r[y]))); g.stroke(); line.forEach(p => { g.beginPath(); g.arc(X(p.r[x]), Y(p.r[y]), 4.5, 0, 7); g.fill(); });
    const tag = (r, text, ring) => { const a = X(r[x]), b = Y(r[y]); g.beginPath(); g.arc(a, b, ring ? 10 : 6, 0, 7); g.lineWidth = ring ? 3 : 2; g.strokeStyle = col('--bone'); g.stroke(); g.font = '600 15px Archivo, sans-serif'; const w = g.measureText(text).width, left = a + w + 20 > W - R; g.textAlign = left ? 'right' : 'left'; const tx = left ? a - 15 : a + 15, ty = b < T + 24 ? b + 22 : b - 10; g.lineWidth = 5; g.strokeStyle = col('--obsidian'); g.strokeText(text, tx, ty); g.fillStyle = col('--bone'); g.fillText(text, tx, ty); };
    const r = now(); const moved = !same(st.d, { ...E.FIRST, actions: st.S.acts ? E.FIRST.actions : 'bare' }); if (moved) tag(st.start, 'Where you started'); tag(r, 'This design', true);
    const inF = front.some(p => same(p.d, st.d)), better = ok.filter(p => E.GOAL[x] * (p.r[x] - r[x]) >= 0 && E.GOAL[y] * (p.r[y] - r[y]) >= 0 && (p.r[x] !== r[x] || p.r[y] !== r[y])).length;
    q('.d-count').textContent = `${num(ok.length)} of ${num(st.all.length)} designs meet your limits, and ${front.length} of those are on the red line. ` + (!E.fits(r, st.lim) ? 'Yours breaks at least one limit.' : inF ? 'Yours is one of them.' : better ? `${num(better)} beat yours on both axes.` : 'Yours is as good as the line.');
    /* the line as a list, for reading and for keyboards */
    const pick = line.length <= 6 ? line : Array.from({ length: 6 }, (_, i) => line[Math.round(i * (line.length - 1) / 5)]);
    q('.d-front').replaceChildren(...pick.map(p => el('li', {}, el('button', { type: 'button', 'aria-pressed': same(p.d, st.d), onclick: () => set(p.d) }, el('b', {}, `${AX[x][1](p.r[x])}, ${AX[y][1](p.r[y])}`), el('span', {}, [short('model', p.d), short('flow', p.d), short('retrieval', p.d)].join(' / '))))));
    if (hover) { g.beginPath(); g.arc(hover.x, hover.y, 7, 0, 7); g.lineWidth = 2; g.strokeStyle = col('--bone'); g.stroke(); }
  }
  function nearest(e) { const b = q('canvas').getBoundingClientRect(), a = e.clientX - b.left, c = e.clientY - b.top; let best = null, m = 900; for (const o of dots) if (o.ok) { const v = (o.x - a) ** 2 + (o.y - c) ** 2; if (v < m) { m = v; best = o; } } return best; }

  function paint(changed) {
    const r = now(); numbers(r); board(r, changed); costs(r); advice(r); plot();
    $$('[data-sys]', root).forEach(b => b.setAttribute('aria-pressed', b.dataset.sys === st.sys)); $$('[data-vendor]', root).forEach(b => b.setAttribute('aria-pressed', b.dataset.vendor === st.vendor));
    q('.d-about').textContent = st.S.about + (same(st.d, { ...E.FIRST, actions: st.S.acts ? E.FIRST.actions : 'bare' }) ? ' This is a quick first version: one agent, the largest model and no safety net. Improve it.' : ''); q('.d-own').hidden = st.vendor !== 'own';
    q('.d-live').textContent = `${money(r.total)} a month all-in, ${r.right.toFixed(1)}% right, ${few(r.harm)} harmful actions.`;
  }

  /* controls */
  E.keys.forEach(key => { const z = q(`[data-zone=${key}]`); zones[key] = z; $('select', z).addEventListener('change', e => set({ [key]: e.target.value })); });
  $$('[data-sys]', root).forEach(b => b.addEventListener('click', () => load(b.dataset.sys)));
  $$('[data-vendor]', root).forEach(b => b.addEventListener('click', () => { st.before = now(); st.vendor = b.dataset.vendor; fresh(); }));
  let wait; const soon = f => { clearTimeout(wait); wait = setTimeout(f, 140); };
  $$('[data-in]', root).forEach(i => i.addEventListener('input', () => { const [a, b] = i.dataset.in.split('.'), v = Math.max(0, Math.min(+i.max || Infinity, +i.value || 0)) / (i.dataset.pct ? 100 : 1); if (b) st.S[a][b] = v; else st.S[a] = a === 'turns' ? Math.max(1, Math.round(v)) : v; st.before = null; soon(() => { if (st.S.corpus > 900000 && st.d.retrieval === 'whole') st.d.retrieval = 'summary'; if (!st.S.acts) st.d.actions = 'bare'; fresh(); }); }));
  $$('[data-own]', root).forEach(i => i.addEventListener('input', () => { const [t, n] = i.dataset.own.split('.'); own[t][1][n] = Math.max(0, +i.value || 0); soon(() => fresh()); }));
  $$('[data-lim]', root).forEach(i => i.addEventListener('input', () => { st.lim[i.dataset.lim] = i.value === '' ? (i.dataset.lim === 'right' ? 0 : Infinity) : +i.value; soon(plot); }));
  for (const a of ['x', 'y']) q(`[data-axis=${a}]`).addEventListener('change', e => { const o = a === 'x' ? 'y' : 'x'; if (st[o] === e.target.value) { st[o] = st[a]; q(`[data-axis=${o}]`).value = st[o]; } st[a] = e.target.value; plot(); });
  q('canvas').addEventListener('click', e => { const o = nearest(e); if (o) { hover = null; q('.d-tip').hidden = true; set(o.p.d); } });
  q('canvas').addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; const o = nearest(e), t = q('.d-tip'); if (o === hover) return; hover = o; t.hidden = !o; if (o) { t.textContent = E.keys.filter(x => x !== 'actions' || st.S.acts).map(x => short(x, o.p.d)).join(' / ') + `. ${money(o.p.r.total)} all-in, ${o.p.r.right.toFixed(1)}% right.`; t.style.left = Math.min(o.x + 14, q('canvas').clientWidth - 270) + 'px'; t.style.top = o.y + 14 + 'px'; } requestAnimationFrame(plot); });
  q('canvas').addEventListener('pointerleave', () => { if (hover) { hover = null; q('.d-tip').hidden = true; plot(); } });
  q('[data-do=best]').addEventListener('click', () => { const ok = st.all.filter(p => E.fits(p.r, st.lim)); if (!ok.length) { q('.d-live').textContent = q('.d-none').textContent = 'No design meets all of your limits. Loosen one of them under the chart.'; return; } q('.d-none').textContent = ''; set(ok.reduce((a, b) => b.r.total < a.r.total ? b : a).d); });
  q('[data-do=reset]').addEventListener('click', () => load(st.sys));
  q('[data-do=link]').addEventListener('click', async e => { const S = E.SYSTEMS[st.sys], ch = {}; $$('[data-in]', root).forEach(i => { const [a, b] = i.dataset.in.split('.'); if ((b ? st.S[a][b] : st.S[a]) !== (b ? S[a][b] : S[a])) ch[i.dataset.in] = b ? st.S[a][b] : st.S[a]; }); const u = new URL(location.href); u.search = '?design=' + [st.sys, st.vendor, ...E.keys.map(x => st.d[x])].join('.') + (Object.keys(ch).length ? '&in=' + encodeURIComponent(JSON.stringify(ch)) : ''); u.hash = 'designer'; const b = e.currentTarget, t = b.textContent; b.textContent = await copy(u.href) ? 'Link copied' : 'Copying was blocked'; setTimeout(() => { b.textContent = t; }, 1800); });
  q('[data-do=adr]').addEventListener('click', () => {
    if (store() && store() !== blank && !confirm('Replace the record you were writing?')) return;
    const r = now(), V = models(), line = (n, x) => `| ${n} | ${money(x.total)} | ${money(x.bill)} | ${x.right.toFixed(1)} | ${few(x.harm)} | ${x.wait.toFixed(1)} |`, ok = E.frontier(st.all.filter(p => E.fits(p.r, st.lim)), 'bill', 'right').filter(p => Math.abs(p.r.right - r.right) >= 1).sort((a, b) => Math.abs(a.r.right - r.right) - Math.abs(b.r.right - r.right)).slice(0, 2);
    const why = Object.entries(r.why).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]).slice(0, 4);
    draft.value = `# ADR [number]: Architecture of the ${st.S.name.toLowerCase()}

- Status: proposed
- Date: ${new Date().toLocaleDateString('en-CA')}
- Models: ${st.d.model === 'cascade' ? `${V.s[0]}, then ${V.l[0]}` : V[st.d.model][0]}

## Context

${st.S.about} It handles ${num(st.S.volume)} tasks a month, with about ${st.S.turns} model calls each. ${Math.round(st.S.unusual * 100)}% are unusual. A failed task costs us about ${money(st.S.fail)} and a harmful action ${money(st.S.incident)}.

[What is happening now, and why we have to choose.]

## Decision

${E.keys.filter(x => x !== 'actions' || st.S.acts).map(x => `- ${D[x].name}: ${short(x, st.d)}`).join('\n')}

## Options we compared

| Design | All-in a month | Model bill | Right, % | Harmful actions | Seconds per reply |
| --- | --- | --- | --- | --- | --- |
${[line('Chosen', r), line('Starting point', st.start), ...ok.map((p, i) => line(`Alternative ${i + 1}: ${diff(st.d, p.d).map(x => short(x, p.d)).join(', ')}`, p.r))].join('\n')}

These are estimates from the hub's design model. Retrieval figures were measured on a sample corpus, prices are list prices from 18 December 2026, and the other rates are assumptions. [Replace them with our own measurements before we accept this.]

## Consequences

- Good: ${money(st.start.total - r.total)} a month less than the starting point, all-in.
${why.map(([c, n]) => `- Still goes wrong: ${CAUSE[c][0].toLowerCase()}, about ${num(n)} tasks a month.`).join('\n')}

## How we'll check

- Run our own cases on this design and compare the share done right with ${r.right.toFixed(0)}%.
- Compare the first month's model bill with ${money(r.bill)}.

## Evidence to keep

- Versions of model, prompt, tools and index for every task.
- [What an auditor or a new colleague would need]

## Revisit when

- Volume, prices or the share of unusual cases changes by more than a third.
`;
    store(draft.value); location.hash = 'adr'; setTimeout(() => { draft.scrollIntoView({ block: 'center' }); draft.focus({ preventScroll: true }); draft.setSelectionRange(0, 0); draft.scrollTop = 0; }, 60);
  });

  /* what one choice does to four systems, on the area pages */
  $$('[data-effect]').forEach(box => {
    const key = box.dataset.effect, sel = el('select', { 'aria-label': 'System' }, ...Object.entries(E.SYSTEMS).filter(([, S]) => key !== 'actions' || S.acts).map(([id, S]) => el('option', { value: id }, S.name))), body = el('div', { class: 'scroll' });
    const show = () => {
      const S = E.SYSTEMS[sel.value], base = E.every(S, 'claude').reduce((a, b) => b.r.total < a.r.total ? b : a), rows = Object.entries(D[key].options).map(([o, name]) => [o, name, E.run(S, { ...base.d, [key]: o }, 'claude')]), low = Math.min(...rows.filter(x => x[2]).map(x => x[2].total));
      body.replaceChildren(el('table', { class: 'num' }, el('thead', {}, el('tr', {}, ...['Choice', 'All-in a month', 'Model bill', 'Right, %', 'Harmful actions', 'Seconds'].map(t => el('th', {}, t)))), el('tbody', {}, ...rows.map(([, name, r]) => r ? el('tr', r.total === low ? { class: 'front' } : {}, ...[name, money(r.total), money(r.bill), r.right.toFixed(1), few(r.harm), r.wait.toFixed(1)].map(t => el('td', {}, t))) : el('tr', {}, el('td', {}, name), el('td', { colspan: 5 }, 'Doesn\'t fit: the documents are larger than a context window.'))))));
    };
    sel.addEventListener('change', show); box.append(el('label', { class: 'pickone' }, 'In the ', sel), body); show();
    box.append(el('a', { href: '#designer', class: 'try' }, 'Change it in the system designer'));
    box.lastChild.addEventListener('click', () => load(sel.value));
  });

  /* start, or open a shared design */
  const ask = new URLSearchParams(location.search), shared = (ask.get('design') || '').split('.');
  load(E.SYSTEMS[shared[0]] ? shared[0] : 'support');
  if (E.SYSTEMS[shared[0]] && shared.length === 2 + E.keys.length && (E.VENDORS[shared[1]] || shared[1] === 'own') && E.keys.every((x, i) => D[x].options[shared[i + 2]])) {
    try { for (const [p, v] of Object.entries(JSON.parse(ask.get('in') || '{}'))) { const i = q(`[data-in="${CSS.escape(p)}"]`), [a, b] = p.split('.'); if (i && Number.isFinite(v) && v >= 0) { if (b) st.S[a][b] = v; else st.S[a] = v; i.value = +(v * (i.dataset.pct ? 100 : 1)).toFixed(3); } } } catch { /* a broken link opens the normal design */ }
    st.vendor = shared[1]; E.keys.forEach((x, i) => { st.d[x] = shared[i + 2]; }); if (!now()) st.d.retrieval = 'summary'; fresh();
  }
  new ResizeObserver(() => { wires(); plot(); }).observe(q('.board')); document.fonts?.ready.then(() => { wires(); plot(); });
})();
