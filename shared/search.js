/* Search for both sites. It reads the page itself, so there is no index to keep up to date.
   window.SEARCH = { name, other: { name, href }, sets: [[kind, selector, title selector], ...] } */
(() => {
  const C = window.SEARCH, $ = (s, n = document) => n.querySelector(s), make = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
  const clean = s => s.replace(/\s+/g, ' ').trim(), fold = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const words = s => fold(s).match(/[a-z0-9]+/g) || [];
  const SMALL = new Set('a an and are as at be by can do does for from how i if in is it its my of on or our should that the this to use we what when where which who why will with you your'.split(' '));
  /* words that people type, and the words the text uses */
  const ALSO = { gdpr: 'personal data', pii: 'personal data', privacy: 'personal data', hitl: 'approval', hallucination: 'made up', hallucinations: 'made up', hallucinate: 'made up', finetune: 'fine tuning', finetuning: 'fine tuning', rlhf: 'reinforcement', jailbreak: 'injection', jailbreaks: 'injection', embeddings: 'vector', expensive: 'cost', price: 'cost', slow: 'latency', chatbot: 'agent', rollout: 'release', forget: 'forgets' };
  /* caching, cached and caches all find cache */
  const stem = t => { const s = t.length > 5 ? t.replace(/(ings?|ed|es|s|e)$/, '') : t; return s.length > 3 ? s : t; };
  let docs, at = -1, shown = [];

  function text(node, skip) {
    const c = node.cloneNode(true);
    c.querySelectorAll(`pre, button, input, textarea, svg, sup, script, style${skip ? ', ' + skip : ''}`).forEach(x => x.remove());
    c.querySelectorAll('p, li, dt, dd, td, th, h2, h3, h4, span, div, summary, small, br').forEach(x => x.after(' '));
    return clean(c.textContent);
  }
  function build() {
    docs = [];
    for (const [kind, selector, title] of C.sets) for (const el of document.querySelectorAll(selector)) {
      const head = title ? $(title, el) : el, section = el.closest('main>section'), page = $('h1', section);
      if (!head) continue;
      const name = text(head, 'small'), body = text(el, 'details details, .ticks');
      docs.push({ el, section, kind, name: kind === 'Experiment' ? 'Experiment: ' + text(page) : name, body, where: page && !['Area', 'Problem'].includes(kind) ? text(page) : '', low: ' ' + words(body).join(' '), lowName: ' ' + words(name).join(' '), n: docs.length });
    }
  }
  /* one wrong, missing, extra or swapped letter */
  function near(a, b) {
    if (Math.abs(a.length - b.length) > 1 || a === b) return a === b;
    let i = 0; while (i < a.length && a[i] === b[i]) i++;
    return a.slice(i + 1) === b.slice(i + 1) || a.slice(i) === b.slice(i + 1) || a.slice(i + 1) === b.slice(i) || (a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2));
  }
  function find(q) {
    const typed = words(q), terms = typed.some(t => !SMALL.has(t)) ? typed.filter(t => !SMALL.has(t)) : typed;
    if (!terms.length) return { hits: [], terms };
    const score = (list, need = list.length) => docs.map(d => {
      let s = 0, met = 0;
      for (const t of list.map(stem)) {
        const inName = d.lowName.includes(' ' + t), count = d.low.split(' ' + t).length - 1;
        if (!inName && !count) continue;
        met++;
        s += (inName ? 12 : 0) + (d.lowName.includes(` ${t} `) || d.lowName.endsWith(' ' + t) ? 6 : 0) + Math.min(count, 5) / (1 + d.body.length / 2500);
      }
      if (met < need) return null;
      s *= met;
      if (list.length > 1 && (d.lowName + d.low).includes(' ' + list.slice(0, -1).concat(stem(list.at(-1))).join(' '))) s += 10;
      return { d, s: s * (d.kind === 'Source' ? .45 : 1) };
    }).filter(Boolean).sort((a, b) => b.s - a.s || a.d.n - b.d.n);
    let hits = score(terms);
    if (hits.length) return { hits, terms };
    const all = new Map(); docs.forEach(d => words(d.name + ' ' + d.body).forEach(w => all.set(w, (all.get(w) || 0) + 1)));
    const fixed = terms.map(t => docs.some(d => (d.low + d.lowName).includes(' ' + t)) || t.length < 4 ? t : [...all].filter(([w]) => near(t, w)).sort((a, b) => b[1] - a[1])[0]?.[0] || t);
    hits = fixed.join() === terms.join() ? [] : score(fixed);
    if (hits.length) return { hits, terms: fixed, fixed: fixed.join(' ') };
    const also = fixed.flatMap(t => ALSO[t] ? ALSO[t].split(' ') : t);
    if (also.join() !== fixed.join()) { hits = score(also); if (!hits.length) hits = score(also, Math.ceil(also.length / 2)); if (hits.length) return { hits, terms: also, fixed: also.join(' ') }; }
    if (fixed.length > 1) hits = score(fixed, Math.ceil(fixed.length / 2));
    return { hits, terms: fixed, loose: hits.length > 0 };
  }
  function marked(str, terms) {
    const out = document.createDocumentFragment(), re = new RegExp(`(?<![\\p{L}\\p{N}])(${terms.map(t => stem(t) + '[\\p{L}\\p{N}]*').join('|')})`, 'giu');
    let last = 0;
    for (const m of str.matchAll(re)) { out.append(str.slice(last, m.index), make('mark', { textContent: m[0] })); last = m.index + m[0].length; }
    out.append(str.slice(last)); return out;
  }
  function snippet(d, terms) {
    const body = d.body.startsWith(d.name) ? d.body.slice(d.name.length).trim() : d.body, low = fold(body), at = terms.flatMap(t => [...low.matchAll(new RegExp(`(?<![a-z0-9])${stem(t)}`, 'g'))].map(m => [m.index, t])), here = a => new Set(at.filter(b => b[0] >= a[0] && b[0] < a[0] + 110).map(b => b[1])).size;
    /* start where most of the words sit close together */
    const i = at.sort((a, b) => here(b) - here(a) || a[0] - b[0])[0]?.[0] ?? 0;
    let a = i < 70 ? 0 : body.indexOf(' ', i - 60) + 1, b = a + 170; if (b < body.length) b = body.lastIndexOf(' ', b);
    return (a ? '… ' : '') + body.slice(a, b) + (b < body.length ? ' …' : '');
  }

  const input = make('input', { type: 'search', id: 'find', placeholder: 'Search ' + C.name, autocomplete: 'off', spellcheck: false });
  input.setAttribute('role', 'combobox'); input.setAttribute('aria-controls', 'found'); input.setAttribute('aria-expanded', 'true'); input.setAttribute('aria-label', 'Search ' + C.name);
  const status = make('p', { className: 's-status' }), list = make('ul', { id: 'found' }), other = make('a', { className: 's-other', href: C.other.href });
  status.setAttribute('role', 'status'); list.setAttribute('role', 'listbox'); list.setAttribute('aria-label', 'Results');
  const close = make('button', { type: 'button', textContent: 'Close' });
  const box = make('dialog', { className: 'search' }, make('div', { className: 's-top' }, input, close), status, list, other);
  box.setAttribute('aria-label', 'Search'); document.body.append(box);

  function pick(i) {
    at = i; [...list.children].forEach((li, n) => li.setAttribute('aria-selected', n === i));
    const li = list.children[i]; if (li) { input.setAttribute('aria-activedescendant', li.id); li.scrollIntoView({ block: 'nearest' }); } else input.removeAttribute('aria-activedescendant');
  }
  function show() {
    const q = input.value.trim(), { hits, terms, fixed, loose } = find(q);
    shown = hits.slice(0, 30).map(h => h.d); list.replaceChildren(); at = -1;
    other.textContent = q ? `Search ${C.other.name} for "${q}"` : `Search ${C.other.name}`;
    other.href = C.other.href + (q ? '?q=' + encodeURIComponent(q) : '');
    status.textContent = !q ? 'Type a word, a tool or a problem. Try "' + C.tries.join('", "') + '".' : !hits.length ? `Nothing here for "${q}". Try fewer or simpler words.` : (fixed ? `Showing "${fixed}". ` : loose ? 'No exact match. These come closest. ' : '') + (hits.length > 30 ? `Best 30 of ${hits.length} results.` : `${hits.length} result${hits.length === 1 ? '' : 's'}.`);
    shown.forEach((d, i) => {
      const li = make('li', { id: 'r' + i }, make('b', {}, marked(d.name, terms)), make('span', { className: 's-where', textContent: !d.where || d.kind === 'Experiment' || d.kind === 'Source' || d.name.startsWith(d.where) ? d.kind : `${d.where}, ${d.kind.toLowerCase()}` }), make('span', { className: 's-text' }, marked(snippet(d, terms), terms)));
      li.setAttribute('role', 'option'); li.addEventListener('click', () => go(d)); list.append(li);
    });
    if (shown.length) pick(0);
  }
  function go(d) {
    box.close();
    const link = d.where ? null : $('a[href^="#"]', d.el);
    if (link) { location.hash = link.hash; return; }
    const move = () => {
      for (let p = d.el; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
      d.el.scrollIntoView({ block: d.el.offsetHeight > innerHeight * .6 ? 'start' : 'center' });
      if (d.el !== d.section) d.el.classList.add('s-hit'); setTimeout(() => d.el.classList.remove('s-hit'), 2200);
      d.el.tabIndex = -1; d.el.focus({ preventScroll: true });
    };
    const hash = '#' + (d.el.id || d.section.id);
    if (location.hash === hash) move(); else { location.hash = hash; setTimeout(move, 80); }
  }
  function open(q = '') { if (!docs) build(); if (!box.open) box.showModal(); if (q) input.value = q; show(); input.focus(); input.select(); }

  input.addEventListener('input', show);
  input.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (shown.length) pick((at + (e.key === 'ArrowDown' ? 1 : -1) + shown.length) % shown.length); }
    else if (e.key === 'Enter' && shown[at]) { e.preventDefault(); go(shown[at]); }
  });
  close.addEventListener('click', () => box.close());
  box.addEventListener('click', e => { if (e.target === box) box.close(); });
  document.querySelectorAll('[data-search]').forEach(b => b.addEventListener('click', () => open()));
  addEventListener('keydown', e => { if ((e.key === '/' && !e.target.closest('input, textarea, select, [contenteditable]') || e.key.toLowerCase() === 'k' && (e.metaKey || e.ctrlKey)) && !box.open) { e.preventDefault(); open(); } });
  const asked = new URLSearchParams(location.search).get('q');
  if (asked) { try { history.replaceState(null, '', location.pathname + location.hash); } catch { /* not allowed in some previews */ } open(asked); }
})();
