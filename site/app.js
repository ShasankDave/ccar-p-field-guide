{
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const DATA = JSON.parse($('#data').textContent);
const STAGES = ['read', 'lab', 'defend'];
const KEY = 'ccar-p-progress-v1';
const today = () => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };

/* progress: the same JSON shape that the ccar-p-tracker skill reads and writes */
let progress = { version: 1, exam: 'CCAR-P', guide: '1.1', objectives: {} };
const clean = p => {
  const out = { version: 1, exam: 'CCAR-P', guide: '1.1', objectives: {} };
  for (const o of DATA.objectives) {
    const v = p?.objectives?.[o.id];
    if (!v) continue;
    out.objectives[o.id] = { read: v.read === true, lab: v.lab === true, defend: v.defend === true, missed: Math.max(0, Math.trunc(Number(v.missed)) || 0), updated: /^\d{4}-\d\d-\d\d$/.test(v.updated) ? v.updated : today() };
  }
  return out;
};
try { progress = clean(JSON.parse(localStorage.getItem(KEY))); } catch { /* no storage here: progress lasts until reload */ }
const of = (id, peek) => peek ? progress.objectives[id] : progress.objectives[id] ||= { read: false, lab: false, defend: false, missed: 0, updated: today() };
const share = list => list.reduce((n, o) => n + STAGES.filter(s => progress.objectives[o.id]?.[s]).length, 0) / (list.length * 3);
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(progress)); } catch { /* as above */ } paint(); };

function paint() {
  for (const d of DATA.domains) {
    const p = Math.round(share(DATA.objectives.filter(o => o.domain === d.id)) * 100);
    $$(`[data-room="${d.id}"]`).forEach(r => r.style.setProperty('--p', p + '%'));
    $(`[data-meter="${d.id}"] i`).style.width = p + '%';
    $(`[data-pct="${d.id}"]`).textContent = p + '%';
  }
  for (const box of $$('input[data-o]')) box.checked = !!progress.objectives[box.dataset.o]?.[box.dataset.s];
  const weighted = DATA.domains.reduce((n, d) => n + d.weight * share(DATA.objectives.filter(o => o.domain === d.id)), 0);
  $('#overall').textContent = `${Math.round(weighted)}% of the blueprint covered, weighted by domain. This measures your study, not your chance of passing.`;
  const next = DATA.objectives.map(o => {
    const p = progress.objectives[o.id] || {};
    const left = STAGES.find(s => !p[s]);
    return { o, left, score: (o.share) * (1 + (p.missed || 0)) * (left ? 1 : p.missed ? .5 : 0) };
  }).filter(x => x.score).sort((a, b) => b.score - a.score).slice(0, 3);
  const verb = { read: 'Read the notes', lab: 'Run the recipe', defend: 'Defend the decision aloud' };
  $('#next').replaceChildren(...next.map(({ o, left }) => {
    const li = document.createElement('li'), a = document.createElement('a');
    a.href = '#o' + o.id.replace('.', '-'); a.textContent = `${o.id} ${o.title}`;
    li.append(a, `: ${(verb[left] || 'Review a missed question').toLowerCase()}`);
    return li;
  }));
  $('#export').value = JSON.stringify(progress);
}
document.addEventListener('change', e => {
  const { o, s } = e.target.dataset;
  if (!o) return;
  const v = of(o); v[s] = e.target.checked; v.updated = today(); save();
});

/* views: #plan, #week, #mock, #d1 to #d7, #architectures, #patterns, #lab, #skills, #sources, and #o3-8 for one objective */
/* the menu: one button on phones, a Domains list on wider screens */
const fold = keep => ['#menu', '#domains'].forEach(b => { if (b !== keep) $(b).setAttribute('aria-expanded', 'false'); });
addEventListener('click', e => {
  const b = e.target.closest('#menu, #domains');
  if (b) { fold('#' + b.id); b.setAttribute('aria-expanded', b.getAttribute('aria-expanded') !== 'true'); }
  else if (!e.target.closest('#links') || e.target.closest('#links a')) fold();
});
addEventListener('keydown', e => {
  const open = e.key === 'Escape' && $('nav.top [aria-expanded=true]');
  if (open) { fold(); open.focus(); }
});

function route() {
  const id = location.hash.slice(1) || 'plan';
  const target = document.getElementById(id);
  const view = target?.closest('main>section') || $('#plan');
  $$('main>section').forEach(s => s.classList.toggle('on', s === view));
  const tab = $$('nav.top a').some(a => a.hash === '#' + view.id) ? view.id : 'plan';   // the skill page has no tab of its own
  $$('nav.top a').forEach(a => { a.hash === '#' + tab ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
  $('#here').textContent = $('nav.top [aria-current]').textContent;
  $('#domains').classList.toggle('in', /^d\d$/.test(view.id));
  fold();
  if (view.id === 'patterns') { const f = $('#machine'); if (!f.src) f.src = f.dataset.src; }
  if (target && target !== view) target.scrollIntoView(); else scrollTo(0, 0);
  if (view.id === 'd2') tape();
  if (view.id === 'd4') noise();
}
addEventListener('hashchange', route);

/* copy buttons */
const copy = async (button, text) => {
  const label = button.textContent;
  try { await navigator.clipboard.writeText(text); button.textContent = 'Copied'; } catch { button.textContent = 'Select and copy'; }
  setTimeout(() => { button.textContent = label; }, 1600);
};
document.addEventListener('click', e => {
  const b = e.target.closest('[data-copy]');
  if (b) copy(b, b.dataset.copy ? $(b.dataset.copy).value : (b.closest('.code').querySelector('pre, textarea')).textContent);
});
$('#load').addEventListener('click', () => {
  try {
    const p = JSON.parse($('#import').value);
    if (p.exam !== 'CCAR-P' || typeof p.objectives !== 'object') throw 0;
    progress = clean(p); save();
    $('#said').textContent = `Loaded ${Object.keys(progress.objectives).length} objectives.`;
  } catch { $('#said').textContent = 'That is not CCAR-P progress. Paste the whole text from Copy progress or from the skill.'; }
});
let armed = 0;
$('#reset').addEventListener('click', e => {
  if (!armed) { e.target.textContent = 'Press again to clear'; armed = setTimeout(() => { armed = 0; e.target.textContent = 'Clear progress'; }, 4000); return; }
  clearTimeout(armed); armed = 0; e.target.textContent = 'Clear progress';
  progress = clean({}); save();
});

/* drill: the check-yourself questions, missed ones more often */
let card = null;
function deal() {
  const scope = $('#scope').value;
  const pool = DATA.objectives.filter(o => (scope === 'all' || o.domain === scope) && o !== card);
  const weight = o => o.share * (1 + 3 * (progress.objectives[o.id]?.missed || 0));
  let r = Math.random() * pool.reduce((n, o) => n + weight(o), 0);
  card = pool.find(o => (r -= weight(o)) <= 0) || pool[0];
  $('#q').textContent = card.q; $('#a').textContent = card.a; $('#about').textContent = `${card.id} ${card.title}`; $('#about').href = '#o' + card.id.replace('.', '-');
  $('#back').hidden = true; $('#show').hidden = false;
}
$('#scope').addEventListener('change', deal);
$('#show').addEventListener('click', () => { $('#back').hidden = false; $('#show').hidden = true; });
$('#knew').addEventListener('click', () => { const v = of(card.id); v.missed = Math.max(0, v.missed - 1); v.updated = today(); save(); deal(); });
$('#missed').addEventListener('click', () => { const v = of(card.id); v.missed += 1; v.defend = false; v.updated = today(); save(); deal(); });

/* motion figure 1: the cache tape. One request a row, coloured by what the cache did. */
const press = (group, value) => $$(`[data-g="${group}"]`).forEach(b => b.setAttribute('aria-pressed', b.dataset.v === value));
const tapeState = { mark: 'end', stamp: 'no' };
let tapeTimer = 0;
function tape() {
  clearTimeout(tapeTimer);
  const { mark, stamp } = tapeState, MANUAL = 20000, ASK = 200, TIME = stamp === 'yes' ? 20 : 0, N = 6;
  const rows = []; let paid = 0, read = 0, plain = 0, cached = false;
  for (let i = 0; i < N; i++) {
    const hit = cached && mark === 'manual' && !TIME;
    const manual = hit ? 'read' : mark === 'none' ? 'full' : 'write';
    const ask = mark === 'end' ? 'write' : 'full';
    const time = !TIME ? 'none' : mark === 'none' ? 'full' : 'write';
    const rate = { read: .05, write: 1.25, full: 1, none: 0 };
    paid += MANUAL * rate[manual] + ASK * rate[ask] + TIME * rate[time]; plain += MANUAL + ASK + TIME;
    if (hit) read += MANUAL;
    cached = mark !== 'none';
    rows.push(`<div><span>${i + 1}</span><b class="${time}">${TIME ? 'date' : ''}</b><b class="${manual}">manual, 20,000: ${{ read: 'read', write: 'written', full: 'full price' }[manual]}</b><b class="${ask}">question</b></div>`);
  }
  const change = Math.round((paid / plain - 1) * 100);
  const why = mark === 'none' ? 'Nothing is marked, so every token is full price.' : TIME ? 'The date changes the first bytes, so no later block can match.' : mark === 'end' ? 'The marker sits after the question, so each request saves an entry that nobody reads.' : 'The marker sits where the prompt stops repeating, so five of six requests read the manual.';
  const done = () => { $('#tape-v').textContent = `${read.toLocaleString('en')} tokens read from cache. Cost against no caching: ${change > 0 ? '+' : ''}${change}%. ${why}`; };
  press('mark', mark); press('stamp', stamp);
  const box = $('#tape'); box.innerHTML = '';
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) { box.innerHTML = rows.join(''); done(); return; }
  let i = 0; $('#tape-v').textContent = 'Sending six requests.';
  (function step() { box.insertAdjacentHTML('beforeend', rows[i++]); if (i < N) tapeTimer = setTimeout(step, 110); else done(); })();
}

/* motion figure 2: 120 experiments that compare two identical prompts */
const noiseState = { cases: '50', trials: '1' };
function noise() {
  const n = noiseState.cases * noiseState.trials, floor = 1 / Math.sqrt(n);
  let seed = 9; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const gaps = Array.from({ length: 120 }, () => { let a = 0, b = 0; for (let i = 0; i < n; i++) { a += rnd() < .8; b += rnd() < .8; } return (b - a) / n; });
  const X = g => 300 + Math.max(-.28, Math.min(.28, g)) * 1000, svg = $('#noise');
  if (!svg.childElementCount) {
    svg.innerHTML = `<title>Score gaps of 120 comparisons between identical prompts</title><rect id="band" y="14" height="126" fill="var(--m-amber-fill)"/><line x1="340" x2="340" y1="14" y2="140" stroke="var(--m-rose-ink)" stroke-width="1.5"/>${gaps.map((_, i) => `<circle cx="300" cy="${22 + (i % 12) * 10}" r="4" fill="var(--m-blue-ink)" opacity=".75"/>`).join('')}${[-20, -10, 0, 10, 20].map(p => `<text x="${300 + p * 10}" y="160" text-anchor="middle" font-size="13" fill="var(--m-ink-soft)">${p > 0 ? '+' : ''}${p}</text>`).join('')}`;
    svg.getBoundingClientRect();
  }
  $('#band').setAttribute('x', X(-floor)); $('#band').setAttribute('width', X(floor) - X(-floor));
  $$('circle', svg).forEach((c, i) => { c.style.cx = X(gaps[i]) + 'px'; c.setAttribute('fill', gaps[i] >= .04 ? 'var(--m-rose-ink)' : 'var(--m-blue-ink)'); });
  const lucky = gaps.filter(g => g >= .04 - 1e-9).length;
  press('cases', noiseState.cases); press('trials', noiseState.trials);
  $('#noise-v').textContent = `${n} runs a side. Noise floor about ±${Math.round(floor * 100)} points. ${lucky} of 120 comparisons show a gain of 4 points or more, and every one of them is luck.`;
}
document.addEventListener('click', e => {
  const b = e.target.closest('[data-g]');
  if (!b) return;
  if (b.dataset.g in tapeState) { tapeState[b.dataset.g] = b.dataset.v; tape(); } else { noiseState[b.dataset.g] = b.dataset.v; noise(); }
});

/* recipe figures that move: play once when a third is visible, again on request */
const still = matchMedia('(prefers-reduced-motion:reduce)');
const play = svg => { svg.setCurrentTime(0); svg.unpauseAnimations(); };
const finish = svg => { svg.pauseAnimations(); svg.setCurrentTime(+svg.dataset.seconds + .1); };
const moving = $$('.moves svg');
const seen = new IntersectionObserver(list => list.forEach(({ target, isIntersecting }) => { if (isIntersecting) { seen.unobserve(target); play(target); } }), { threshold: .35 });
moving.forEach(svg => { if (still.matches) finish(svg); else { svg.pauseAnimations(); svg.setCurrentTime(0); seen.observe(svg); } });
addEventListener('beforeprint', () => moving.forEach(svg => { seen.unobserve(svg); finish(svg); }));
document.addEventListener('click', e => { const b = e.target.closest('[data-replay]'); if (b) play($('svg', b.closest('figure'))); });

/* the machine page follows this page's theme */
const tellTheme = () => {
  const t = document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
  $('#machine').contentWindow?.postMessage('theme:' + t, '*');
};
$('#machine').addEventListener('load', tellTheme);
new MutationObserver(tellTheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

paint(); deal();
window.lab = { DATA, of, save, today };
addEventListener('DOMContentLoaded', route);
}
