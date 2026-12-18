/* Lessons: one diagram that you run, break and fix. The story for each is in content/lessons.json. */
(() => {
  const LESSONS = JSON.parse($('#lessons').textContent), calm = matchMedia('(prefers-reduced-motion: reduce)');
  const saved = () => { try { return JSON.parse(localStorage.getItem('hub-lessons') || '[]'); } catch { return []; } };
  const save = v => { try { localStorage.setItem('hub-lessons', JSON.stringify(v)); } catch { /* private window */ } };
  let done = saved(), live = null;

  class Player {
    constructor(section) {
      this.root = section; this.data = LESSONS.find(l => l.id === section.dataset.lesson); this.phase = 'run'; this.step = -1; this.seen = new Set(); this.playing = false; this.token = 0;
      const q = s => $(s, section);
      this.el = { stage: q('.stage'), tell: q('.tell'), play: q('[data-do=play]'), back: q('[data-do=back]'), next: q('[data-do=next]'), anti: q('.anti'), pat: q('.pat'), on: q('.on-go'), quiz: q('.quiz'), after: q('.after'), dots: q('.dots') };
      $$('[data-phase]', section).forEach(b => b.addEventListener('click', () => this.start(b.dataset.phase)));
      this.el.play.addEventListener('click', () => { if (this.playing) this.pause(); else { if (this.step >= this.steps.length - 1) this.reset(); this.run(); } });
      this.el.back.addEventListener('click', () => { this.pause(); this.jump(this.step - 1); });
      this.el.next.addEventListener('click', () => { this.pause(); if (this.step < this.steps.length - 1) this.show(this.step + 1); });
      this.el.on.addEventListener('click', () => { const to = { run: 'brk', brk: 'fix' }[this.phase]; if (to) { this.start(to); $('.tabs', section).scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' }); } });
      $$('.quiz button', section).forEach(b => b.addEventListener('click', () => this.answer(b)));
      new ResizeObserver(() => { if (this === live && this.width !== this.el.stage.clientWidth) { this.draw(); this.notes(); } }).observe(this.el.stage);
    }
    get part() { return this.data[this.phase]; }
    get steps() { return this.part.steps; }
    start(phase) {
      this.pause(); this.phase = phase; this.seen.add(phase);
      $$('[data-phase]', this.root).forEach(b => b.setAttribute('aria-pressed', b.dataset.phase === phase));
      this.el.stage.dataset.mode = phase; this.draw(); this.reset(); this.cards();
      if (calm.matches) this.show(0); else this.run();
    }
    reset() { this.step = -1; this.notes(); this.el.tell.textContent = ''; this.marks(); }
    cards() {
      const end = this.step >= this.steps.length - 1, p = this.phase;
      this.el.anti.hidden = !(p === 'brk' && end || p === 'fix'); this.el.pat.hidden = !(p === 'fix' && end);
      this.el.on.hidden = !(end && p !== 'fix'); this.el.on.textContent = p === 'run' ? `Break it: ${this.data.breakLabel}` : 'Fix it';
      const finished = p === 'fix' && end || done.includes(this.data.id); this.el.quiz.hidden = this.el.after.hidden = !finished;
    }
    marks() {
      this.el.dots.replaceChildren(...this.steps.map((_, i) => el('i', i <= this.step ? { class: 'on' } : {})));
      this.el.back.disabled = this.step < 1; this.el.next.disabled = this.step >= this.steps.length - 1;
      this.el.play.textContent = this.playing ? 'Pause' : this.step >= this.steps.length - 1 ? 'Play again' : 'Play';
    }
    /* places the boxes on a small grid, which turns upright on a phone */
    draw() {
      const { stage } = this.el, W = this.width = stage.clientWidth; if (!W) return;
      const nodes = Object.entries(this.part.nodes), tall = W < 640, a = nodes.map(([, n]) => [n[1], n[2]]), xs = [...new Set(a.map(p => p[0]))].sort(), ys = [...new Set(a.map(p => p[1]))].sort();
      const cols = tall ? ys : xs, rows = tall ? xs : ys, w = Math.min(tall ? 160 : 190, W / cols.length - (tall ? 10 : 56)), gapY = tall ? 124 : 132, H = rows.length * gapY + (rows.length === 1 ? 70 : 10);
      stage.style.height = H + 'px'; stage.replaceChildren(); this.at = {}; this.box = {};
      const svg = el('svg:svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }); stage.append(svg);
      const fresh = this.phase === 'fix' ? nodes.filter(([k, n]) => !Object.values(this.data.brk.nodes).some(m => m[0] === n[0])).map(([k]) => k) : [];
      for (const [k, [name, x, y, kind]] of nodes) {
        const c = cols.indexOf(tall ? y : x), r = rows.indexOf(tall ? x : y), cx = cols.length === 1 ? W / 2 : w / 2 + 2 + c * (W - w - 4) / (cols.length - 1), cy = rows.length === 1 ? H / 2 : gapY / 2 + r * (H - gapY) / (rows.length - 1);
        const d = el('div', { class: `node ${kind || ''} ${fresh.includes(k) ? 'fresh' : ''}`, style: `left:${cx}px;top:${cy}px;width:${w}px` }, el('b', {}, name), el('span', {}));
        stage.append(d); this.box[k] = d; this.at[k] = [cx, cy];
      }
      const drawn = new Set(); for (const [f, t, kind] of [...this.steps, ...(this.part.links || [])]) { const id = [f, t].sort().join(); if (f === t || drawn.has(id)) continue; drawn.add(id); const [A, B] = [this.at[f], this.at[t]]; svg.append(el('svg:line', { x1: A[0], y1: A[1], x2: B[0], y2: B[1], ...(kind === 'skipped' ? { class: 'skipped' } : {}) })); }
    }
    notes(upTo = this.step) {
      const last = {}; for (const s of this.steps.slice(0, upTo + 1)) Object.assign(last, s[4] || {});
      for (const [k, d] of Object.entries(this.box || {})) { const [t, tone] = last[k] || []; $('span', d).textContent = t || ''; d.classList.toggle('good', tone === 'good'); d.classList.toggle('bad', tone === 'bad'); d.classList.remove('now'); }
    }
    edge(k, toward) { const d = this.box[k], [x, y] = this.at[k], dx = toward[0] - x, dy = toward[1] - y, s = Math.min(1, Math.min((d.offsetWidth / 2 + 6) / Math.abs(dx || 1e-6), (d.offsetHeight / 2 + 6) / Math.abs(dy || 1e-6))); return [x + dx * s, y + dy * s]; }
    async show(i) {
      const me = ++this.token, [from, to, label, say, , flag] = this.steps[i]; $$('.msg', this.el.stage).forEach(m => m.remove());
      this.step = i; this.notes(i - 1); this.el.tell.textContent = say; this.marks();
      if (from === to) { this.box[from].classList.add('now'); }
      else if (label) {
        const A = this.edge(from, this.at[to]), B = this.edge(to, this.at[from]), end = flag === 'lost' ? [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2] : B, m = el('div', { class: 'msg' }, label); this.el.stage.append(m);
        const W = this.width, half = m.offsetWidth / 2 + 2, put = ([x, y]) => `translate(${Math.min(Math.max(x, half), W - half)}px,${y}px) translate(-50%,-50%)`, mid = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
        m.style.transform = put(flag === 'lost' ? end : mid);
        if (!calm.matches) await m.animate([{ transform: put(A), opacity: 0 }, { opacity: 1, offset: .15 }, { transform: put(end), opacity: 1 }], { duration: 950, easing: 'ease-in-out' }).finished.catch(() => {});
        if (me !== this.token) return; m.style.transform = put(end);
        if (flag === 'lost') { m.classList.add('lost'); m.append(' (lost)'); } else if (!calm.matches) { m.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 260, fill: 'forwards' }); } else m.style.transform = put(mid);
      }
      if (me !== this.token) return; this.notes(i); if (from === to) this.box[from].classList.add('now'); this.marks(); this.cards(); if (i === this.steps.length - 1 && this.part.end) this.el.tell.textContent = `${say} ${this.part.end}`;
    }
    jump(i) { this.token++; $$('.msg', this.el.stage).forEach(m => m.remove()); if (i < 0) return this.reset(); this.step = i; this.notes(); this.el.tell.textContent = this.steps[i][3]; this.marks(); this.cards(); }
    async run() {
      this.playing = true; const id = this.loop = {}; this.marks();
      while (this.playing && this.loop === id && this.step < this.steps.length - 1) { await this.show(this.step + 1); if (this.step < this.steps.length - 1) await new Promise(r => setTimeout(r, 900 + this.steps[this.step][3].length * 26)); }
      if (this.loop === id) { this.playing = false; this.marks(); }
    }
    pause() { this.playing = false; this.loop = null; this.marks?.(); }
    answer(b) {
      const right = b.hasAttribute('data-right'); $$('.quiz button', this.root).forEach(x => { x.classList.remove('yes', 'no'); }); b.classList.add(right ? 'yes' : 'no');
      const w = $('.why', this.root); w.hidden = false; w.textContent = (right ? 'Right. ' : 'Not quite. ') + (right ? this.data.quiz.why : 'Look at the diagram again and try another answer.');
      if (right && !done.includes(this.data.id)) { done = [...done, this.data.id]; save(done); home(); }
    }
  }
  const players = {}; $$('.lesson').forEach(s => { players[s.id] = new Player(s); });
  function home() {
    $$('.path li').forEach(li => li.classList.toggle('done', done.includes(li.dataset.id)));
    const next = LESSONS.find(l => !done.includes(l.id)), go = $('#begin'); go.textContent = !done.length ? 'Start the first lesson' : next ? 'Continue' : 'All ten done. Start over?'; go.href = '#lesson-' + (next || LESSONS[0]).id;
  }
  function open() { const p = players[location.hash.slice(1)]; if (p === live) return; if (live) live.pause(); live = p || null; if (p) p.start('run'); }
  addEventListener('hashchange', open); home(); open();
})();
