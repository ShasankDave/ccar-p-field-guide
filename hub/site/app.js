const $ = (s, n = document) => n.querySelector(s), $$ = (s, n = document) => [...n.querySelectorAll(s)];
const DATA = JSON.parse($('#data').textContent);
const fmt = v => Math.abs(v) >= 1000 || Number.isInteger(v) ? Math.round(v).toLocaleString('en') : String(+v.toFixed(2));
const el = (tag, attrs = {}, ...kids) => { const n = tag.startsWith('svg:') ? document.createElementNS('http://www.w3.org/2000/svg', tag.slice(4)) : document.createElement(tag); for (const [k, v] of Object.entries(attrs)) k === 'onclick' ? n.addEventListener('click', v) : n.setAttribute(k, v); n.append(...kids); return n; };

/* sections and menu */
const fold = keep => ['#menu', '#areas'].forEach(b => { if (b !== keep) $(b).setAttribute('aria-expanded', 'false'); });
function route() {
  const id = location.hash.slice(1) || 'start', target = document.getElementById(id), view = target?.closest('main>section') || $('#start');
  $$('main>section').forEach(s => s.classList.toggle('on', s === view));
  $$('#links a').forEach(a => a.hash === '#' + view.id ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  $('#here').textContent = $('#links [aria-current]').textContent;
  $('#areas').classList.toggle('in', view.id in DATA.labs);
  fold();
  if (target && target !== view) target.scrollIntoView(); else scrollTo(0, 0);
  if (DATA.labs[view.id]) draw(view.id);
}
addEventListener('click', e => {
  const b = e.target.closest('#menu, #areas');
  if (b) { fold('#' + b.id); b.setAttribute('aria-expanded', b.getAttribute('aria-expanded') !== 'true'); }
  else if (!e.target.closest('#links') || e.target.closest('#links a')) fold();
});
addEventListener('keydown', e => { const open = e.key === 'Escape' && $('nav.top [aria-expanded=true]'); if (open) { fold(); open.focus(); } });

/* Pareto explorer */
const state = {};
const beats = (a, b, keys) => { let better = false; for (const [k, dir] of keys) { const x = dir === 'low' ? a.m[k] - b.m[k] : b.m[k] - a.m[k]; if (x > 0) return false; if (x < 0) better = true; } return better; };
const scale = (lab, k) => {
  const [, , log] = lab.metrics[k], v = lab.options.map(o => o.m[k]), f = log ? x => Math.log10(Math.max(x, 1)) : x => x, g = log ? x => 10 ** x : x => x;
  const lo = f(Math.min(...v)), hi = f(Math.max(...v));
  return { f, g, lo, hi, log, at: p => p <= 0 ? Math.min(...v) : p >= 1 ? Math.max(...v) : g(lo + p * (hi - lo)) };
};
function ticks(s) {
  if (s.log) { const t = []; for (let e = Math.floor(s.lo); e <= Math.ceil(s.hi); e++) for (const m of [1, 3]) { const v = m * 10 ** e; if (s.f(v) >= s.lo - .001 && s.f(v) <= s.hi + .001) t.push(v); } return t; }
  const raw = (s.hi - s.lo) / 4, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map(x => x * p).find(x => x >= raw), t = [];
  for (let v = Math.ceil(s.lo / step) * step; v <= s.hi + 1e-9; v += step) t.push(+v.toFixed(6));
  return t;
}
function setup(id) {
  const root = $(`[data-lab="${id}"]`), lab = DATA.labs[id], keys = Object.keys(lab.metrics);
  state[id] = { root, lab, keys, third: false, group: null, sel: lab.options.find(o => o.name === DATA.areas[id].pick), lim: Object.fromEntries(keys.map(k => [k, lab.metrics[k][1] === 'high' ? 0 : 1])) };
  $$('input[type=range]', root).forEach(i => i.addEventListener('input', () => { state[id].lim[i.dataset.m] = i.value / 100; draw(id); }));
  $('[data-third]', root).addEventListener('change', e => { state[id].third = e.target.checked; draw(id); });
  $$('.chips button', root).forEach(b => b.addEventListener('click', () => { const s = state[id]; s.group = s.group === b.dataset.group ? null : b.dataset.group; $$('.chips button', root).forEach(x => x.setAttribute('aria-pressed', x.dataset.group === s.group)); draw(id); }));
}
function draw(id) {
  const s = state[id], { root, lab, keys } = s, [xk, yk] = keys, svg = $('.chart svg', root), small = root.clientWidth < 640;
  const W = small ? 420 : 780, H = small ? 400 : 470, L = 52, R = 16, T = 34, B = 56;
  const X = scale(lab, xk), Y = scale(lab, yk), px = v => L + 8 + (X.f(v) - X.lo) / (X.hi - X.lo) * (W - L - R - 16), py = v => H - B - 8 - (Y.f(v) - Y.lo) / (Y.hi - Y.lo) * (H - T - B - 16);
  const limit = Object.fromEntries(keys.map(k => [k, scale(lab, k).at(s.lim[k])]));
  const ok = o => keys.every(k => lab.metrics[k][1] === 'low' ? o.m[k] <= limit[k] + 1e-9 : o.m[k] >= limit[k] - 1e-9);
  const goals = keys.slice(0, s.third ? 3 : 2).map(k => [k, lab.metrics[k][1]]);
  const inside = lab.options.filter(ok), front = inside.filter(o => !inside.some(b => beats(b, o, goals)));
  if (!s.sel || !ok(s.sel)) s.sel = front.length ? [...front].sort((a, b) => px(a.m[xk]) - px(b.m[xk]))[Math.floor(front.length / 2)] : null;
  $$('.lim', root).forEach(l => { const k = $('input', l).dataset.m; $('output', l).textContent = (lab.metrics[k][1] === 'low' ? 'at most ' : 'at least ') + fmt(limit[k] < 10 ? +limit[k].toFixed(1) : Math.round(limit[k])); });
  const focused = document.activeElement?.closest?.('.pt')?.dataset.n;
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.replaceChildren();
  for (const v of ticks(X)) svg.append(el('svg:line', { x1: px(v), x2: px(v), y1: T, y2: H - B, class: 'grid' }), el('svg:text', { x: px(v), y: H - B + 20, 'text-anchor': 'middle' }, fmt(v)));
  for (const v of ticks(Y)) svg.append(el('svg:line', { x1: L, x2: W - R, y1: py(v), y2: py(v), class: 'grid' }), el('svg:text', { x: L - 8, y: py(v) + 5, 'text-anchor': 'end' }, fmt(v)));
  const better = k => lab.metrics[k][1] === 'low' ? 'less is better' : 'more is better';
  svg.append(el('svg:text', { x: L, y: 16, class: 'ax' }, `${lab.metrics[yk][0]} (${better(yk)})`), el('svg:text', { x: W - R, y: H - 12, 'text-anchor': 'end', class: 'ax' }, `${lab.metrics[xk][0]} (${better(xk)})`));
  if (!s.third && front.length > 1) svg.append(el('svg:polyline', { points: [...front].sort((a, b) => px(a.m[xk]) - px(b.m[xk])).map(o => `${px(o.m[xk])},${py(o.m[yk])}`).join(' '), fill: 'none', stroke: 'var(--ember)', 'stroke-width': 2 }));
  const boxes = [], order = [...lab.options].sort((a, b) => front.includes(a) - front.includes(b) || (a === s.sel) - (b === s.sel));
  for (const o of order) {
    const isFront = front.includes(o), c = ['pt', isFront && 'front', !ok(o) && 'out', s.group && o.group !== s.group && 'dim', o === s.sel && 'sel'].filter(Boolean).join(' '), x = px(o.m[xk]), y = py(o.m[yk]);
    const g = el('svg:g', { class: c, tabindex: 0, role: 'button', 'data-n': o.name, 'aria-pressed': o === s.sel, 'aria-label': `${o.name}. ${keys.map(k => `${lab.metrics[k][0]}: ${fmt(o.m[k])}`).join('. ')}${isFront ? '. On the frontier' : ''}` }, el('svg:title', {}, o.name), el('svg:circle', { cx: x, cy: y, r: 13, class: 'hit' }), el('svg:circle', { cx: x, cy: y, r: o === s.sel ? 8 : isFront ? 6 : 4.5, class: 'dot' }));
    const pick = () => { s.sel = o; draw(id); };
    g.addEventListener('click', pick); g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
    svg.append(g);
  }
  /* label the chosen design first, then others on the frontier where there is room */
  const pts = lab.options.map(o => [px(o.m[xk]), py(o.m[yk])]);
  for (const o of [s.sel, ...(small ? [] : front)].filter((o, i, a) => o && a.indexOf(o) === i && (!s.group || o.group === s.group || o === s.sel))) {
    const x = px(o.m[xk]), y = py(o.m[yk]), w = o.name.length * 7.2;
    for (const [dx, dy, anchor] of [[12, 18, 'start'], [12, -9, 'start'], [-12, -9, 'end'], [-12, 18, 'end']]) {
      const x0 = anchor === 'start' ? x + dx : x + dx - w, box = [x0, y + dy - 13, x0 + w, y + dy + 4];
      if (box[0] < L || box[2] > W - 2 || box[1] < T - 12 || box[3] > H - B + 4) continue;
      if (boxes.some(b => box[0] < b[2] + 6 && box[2] > b[0] - 6 && box[1] < b[3] && box[3] > b[1]) || (o !== s.sel && pts.some(([a, b]) => a > box[0] - 5 && a < box[2] + 5 && b > box[1] - 4 && b < box[3] + 4))) continue;
      boxes.push(box); svg.append(el('svg:text', { x: x + dx, y: y + dy, 'text-anchor': anchor, class: 'lab-t', 'pointer-events': 'none' }, o.name)); break;
    }
  }
  $('.count', root).textContent = inside.length ? `${inside.length} of ${lab.options.length} designs fit your limits. ${front.length} of those ${front.length === 1 ? 'is' : 'are'} worth considering.` : 'Nothing fits these limits. Loosen the one you can live with.';
  const box = $('.chosen', root); box.hidden = !s.sel; box.replaceChildren();
  if (s.sel) {
    const rivals = inside.filter(b => beats(b, s.sel, goals));
    box.append(el('h3', {}, s.sel.name), el('p', {}, s.sel.note + (rivals.length ? ` ${rivals[0].name} beats it on your goals.` : '')), el('dl', {}, ...keys.flatMap(k => [el('dt', {}, lab.metrics[k][0]), el('dd', {}, fmt(s.sel.m[k]))])), el('button', { type: 'button', class: 'go', onclick: () => start(id, front, limit) }, 'Start a decision record'));
  }
  if (focused) $$('.pt', svg).find(p => p.dataset.n === focused)?.focus();
}

/* decision records */
const blank = `# ADR [number]: [What we decided, as a full sentence]

- Status: proposed
- Date: ${new Date().toLocaleDateString('en-CA')}
- Area: [area]

## Context

[What is happening now, and why we have to choose.]

## What matters

- [The limit or goal that will decide this]

## Options

[The designs we compared, with the same measures for each.]

## Decision

[What we chose and the reason in one or two sentences.]

## Consequences

- Good: [what gets better]
- Bad: [what gets worse, and who carries it]

## How we'll check

- [The test that would show that we were wrong]

## Evidence to keep

- [What an auditor or a new colleague would need]

## Revisit when

- [The change that reopens this decision]
`;
const draft = $('#draft');
function store(v) { try { v === undefined ? 0 : localStorage.setItem('hub-adr', v); return localStorage.getItem('hub-adr'); } catch { return null; } }
draft.value = store() || blank;
draft.addEventListener('input', () => store(draft.value));
function start(id, front, limit) {
  const { lab, keys, sel } = state[id], area = DATA.areas[id];
  if (store() && store() !== blank && !confirm('Replace the record you were writing?')) return;
  const near = [sel, ...front.filter(o => o !== sel).sort((a, b) => Math.abs(a.m[keys[1]] - sel.m[keys[1]]) - Math.abs(b.m[keys[1]] - sel.m[keys[1]])).slice(0, 3)];
  const rows = near.map(o => `| ${o.name}${o === sel ? ' (chosen)' : ''} | ${keys.map(k => fmt(o.m[k])).join(' | ')} |`).join('\n');
  const limits = keys.map(k => `- ${lab.metrics[k][0]}: ${lab.metrics[k][1] === 'low' ? 'at most' : 'at least'} ${fmt(Math.round(limit[k] * 10) / 10)}`).join('\n');
  draft.value = blank.replace('[What we decided, as a full sentence]', `Use "${sel.name}" [for what]`).replace('[area]', area.title)
    .replace('- [The limit or goal that will decide this]', limits)
    .replace('[The designs we compared, with the same measures for each.]', `| Option | ${keys.map(k => lab.metrics[k][0]).join(' | ')} |\n|${' --- |'.repeat(keys.length + 1)}\n${rows}\n\nThese figures come from the hub's experiment (${area.kind.toLowerCase()}), not from our system. [Replace them with our own before we accept this.]`)
    .replace('[What we chose and the reason in one or two sentences.]', `We use "${sel.name}". ${sel.note}\n\n[Why this one, for us.]`)
    .replace('- [What an auditor or a new colleague would need]', area.evidence.map(e => '- ' + e).join('\n'));
  store(draft.value); location.hash = 'adr'; setTimeout(() => { draft.scrollIntoView({ block: 'center' }); draft.focus({ preventScroll: true }); draft.setSelectionRange(0, 0); draft.scrollTop = 0; }, 60);
}
const say = t => { $('#said').textContent = t; setTimeout(() => { $('#said').textContent = ''; }, 2500); };
const copy = async text => { try { await navigator.clipboard.writeText(text); return true; } catch { return false; } };
$('#copy').addEventListener('click', async () => { if (await copy(draft.value)) say('Copied'); else { draft.select(); say('Press Ctrl or Cmd + C to copy'); } });
$('#save').addEventListener('click', () => { const u = URL.createObjectURL(new Blob([draft.value], { type: 'text/markdown' })); el('a', { href: u, download: 'adr.md' }).click(); setTimeout(() => URL.revokeObjectURL(u), 1000); say('Saved as adr.md'); });
$('#fresh').addEventListener('click', () => { if (draft.value === blank || confirm('Clear this record?')) { draft.value = blank; store(blank); } });
$$('[data-md]').forEach(b => b.addEventListener('click', async () => { const t = b.textContent; b.textContent = await copy(DATA.adrs[b.dataset.md]) ? 'Copied' : 'Copying was blocked'; setTimeout(() => { b.textContent = t; }, 1800); }));

document.addEventListener('click', async e => { const b = e.target.closest('[data-code]'); if (b) { b.textContent = await copy(b.nextElementSibling.textContent) ? 'Copied' : 'Blocked'; setTimeout(() => { b.textContent = 'Copy'; }, 1600); } });

/* break-even */
function even() {
  const v = k => Math.max(0, +$('#e-' + k).value || 0), save = v('n') / 1000 * (v('big') - v('small')) - v('run'), eur = x => '€' + Math.round(x).toLocaleString('en');
  $('#e-out').textContent = save <= 0 ? `It never pays off: each month costs ${eur(-save)} more than the large model.` : `It saves ${eur(save)} a month and pays for itself in ${Math.ceil(v('fix') / save)} month${Math.ceil(v('fix') / save) === 1 ? '' : 's'}. Will the base model and the task stay the same for that long?`;
}
$$('#even input').forEach(i => i.addEventListener('input', even)); even();

Object.keys(DATA.labs).forEach(setup);
addEventListener('hashchange', route); route();
let wide = innerWidth; addEventListener('resize', () => { if (innerWidth !== wide) { wide = innerWidth; const on = $('main>section.on').id; if (DATA.labs[on]) draw(on); } });
