{
/* Mock exams, the seven-day plan and in-page Python. Uses `lab` from app.js for shared progress. */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const { DATA, of, save, today } = window.lab;
const store = (key, value) => { try { if (value === undefined) return JSON.parse(localStorage.getItem(key)); value === null ? localStorage.removeItem(key) : localStorage.setItem(key, JSON.stringify(value)); } catch { /* no storage: state lasts until reload */ } return null; };
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const domainOf = q => 'd' + q.o[0];
const nameOf = id => DATA.domains.find(d => d.id === id).name;

/* ---------- mock exams ---------- */
/* saved quizzes point at questions by position, so add new questions at the end of the file */
const PACE = 120 / 70; /* minutes a question, the real exam's pace */
const QUIZ = 'ccar-p-quiz-v1', PAST = 'ccar-p-quiz-history-v1';
const BANK = DATA.questions;
let quiz = store(QUIZ), past = store(PAST);
if (!Array.isArray(past)) past = [];
const valid = q => q && Array.isArray(q.items) && q.items.length && q.items.every(i => BANK[i.q] && Array.isArray(i.order) && Array.isArray(i.pick)) && q.at < q.items.length;
if (!valid(quiz)) quiz = null;
let clock = 0;

function start(kind) {
  let pool;
  const all = BANK.map((_, i) => i);
  const core = all.filter(i => !BANK[i].set);
  if (kind === 'diagnostic') pool = DATA.domains.flatMap(d => { const seen = new Set(); return shuffle(core.filter(i => domainOf(BANK[i]) === d.id)).filter(i => !seen.has(BANK[i].o) && seen.add(BANK[i].o)).slice(0, 2); });
  else if (kind === 'full') pool = core;
  else if (['found', 'artifact', 'hard'].includes(kind)) pool = all.filter(i => BANK[i].set === kind);
  else if (kind === 'missed') pool = all.filter(i => of(BANK[i].o, true)?.missed);
  else pool = core.filter(i => domainOf(BANK[i]) === kind);
  if (!pool.length) { $('#mock-note').textContent = 'Nothing is marked missed. Take a quiz first, or pick another set.'; return; }
  const items = shuffle(pool).map(q => ({ q, order: shuffle([...Array(BANK[q].a.length + BANK[q].x.length).keys()]), pick: [], flag: false }));
  quiz = { kind, items, at: 0, ends: Date.now() + Math.round(items.length * PACE) * 6e4, done: false };
  store(QUIZ, quiz); drawQuiz(true); scrollTo(0, 0);
}
const text = (q, i) => i < q.a.length ? q.a[i] : q.x[i - q.a.length];
const right = item => { const q = BANK[item.q]; return item.pick.length === q.a.length && item.pick.every(i => i < q.a.length); };

function finish() {
  quiz.done = true;
  for (const item of quiz.items) {
    const v = of(BANK[item.q].o);
    if (right(item)) { if (quiz.kind === 'missed') v.missed = Math.max(0, v.missed - 1); } else { v.missed += 1; v.defend = false; }
    v.updated = today();
  }
  past.push({ day: today(), kind: quiz.kind, right: quiz.items.filter(right).length, of: quiz.items.length });
  past = past.slice(-20);
  store(PAST, past); store(QUIZ, quiz); save(); drawQuiz(true); scrollTo(0, 0);
}
const label = kind => ({ diagnostic: 'Diagnostic', full: 'Full mock', missed: 'Missed questions', found: 'Foundations check', artifact: 'Artifact clinic', hard: 'Hard scenarios' })[kind] || `${nameOf(kind)} quiz`;

function drawQuiz(focus) {
  clearInterval(clock);
  $('#mock-start').hidden = !!quiz; $('#mock-run').hidden = !quiz || quiz.done; $('#mock-end').hidden = !quiz?.done;
  $('#mock-past').replaceChildren(...past.slice().reverse().map(p => el('li', {}, `${p.day}: ${DATA.domains.some(d => d.id === p.kind) || ['diagnostic', 'full', 'missed', 'found', 'artifact', 'hard'].includes(p.kind) ? label(p.kind) : 'Quiz'}, ${Number(p.right)} of ${Number(p.of)} (${Math.round(p.right / p.of * 100)}%)`)));
  $('#mock-past-box').hidden = !past.length;
  if (!quiz) return;
  if (quiz.done) return drawResult(focus);
  const item = quiz.items[quiz.at], q = BANK[item.q], need = q.a.length;
  $('#mock-title').textContent = `${label(quiz.kind)}: question ${quiz.at + 1} of ${quiz.items.length}`;
  $('#mock-q').textContent = q.q;
  $('#mock-art').hidden = !q.art; $('#mock-art').textContent = q.art || '';
  $('#mock-pick').textContent = need > 1 ? `Select ${need}.` : 'Select one.';
  $('#mock-options').replaceChildren(...item.order.map(i => {
    const input = el('input', { type: need > 1 ? 'checkbox' : 'radio', name: 'mock-option', checked: item.pick.includes(i) });
    input.addEventListener('change', () => {
      item.pick = need > 1 ? (input.checked ? [...item.pick, i] : item.pick.filter(x => x !== i)) : [i];
      if (item.pick.length > need) { item.pick = item.pick.filter(x => x !== i); input.checked = false; }
      store(QUIZ, quiz); strip();
    });
    return el('label', { className: 'option' }, input, el('span', {}, text(q, i)));
  }));
  $('#mock-flag').setAttribute('aria-pressed', item.flag);
  $('#mock-prev').disabled = quiz.at === 0;
  $('#mock-next').disabled = quiz.at === quiz.items.length - 1;
  strip();
  const tick = () => {
    const left = Math.ceil((quiz.ends - Date.now()) / 1000);
    if (left <= 0) { clearInterval(clock); finish(); return; }
    $('#mock-time').textContent = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')} left`;
  };
  clock = setInterval(tick, 1000); tick();
  if (focus) $('#mock-title').focus({ preventScroll: true });
}
function strip() {
  $('#mock-strip').replaceChildren(...quiz.items.map((item, i) => {
    const b = el('button', { type: 'button', textContent: i + 1, className: (item.pick.length === BANK[item.q].a.length ? 'has ' : '') + (item.flag ? 'flag' : '') });
    b.setAttribute('aria-label', `Question ${i + 1}${item.pick.length ? ', answered' : ''}${item.flag ? ', flagged' : ''}`);
    if (i === quiz.at) b.setAttribute('aria-current', 'true');
    b.addEventListener('click', () => go(i));
    return b;
  }));
  const open = quiz.items.filter(i => i.pick.length < BANK[i.q].a.length).length;
  $('#mock-open').textContent = open ? `${open} unanswered` : 'All answered';
}
const go = i => { quiz.at = Math.max(0, Math.min(quiz.items.length - 1, i)); store(QUIZ, quiz); drawQuiz(true); };
$('#mock-prev').addEventListener('click', () => go(quiz.at - 1));
$('#mock-next').addEventListener('click', () => go(quiz.at + 1));
$('#mock-flag').addEventListener('click', () => { const i = quiz.items[quiz.at]; i.flag = !i.flag; store(QUIZ, quiz); $('#mock-flag').setAttribute('aria-pressed', i.flag); strip(); });
let sure = 0;
$('#mock-finish').addEventListener('click', e => {
  const open = quiz.items.some(i => i.pick.length < BANK[i.q].a.length);
  if (open && !sure) { e.target.textContent = 'Finish with gaps?'; sure = setTimeout(() => { sure = 0; e.target.textContent = 'Finish'; }, 4000); return; }
  clearTimeout(sure); sure = 0; e.target.textContent = 'Finish'; finish();
});
$('#mock-again').addEventListener('click', () => { quiz = null; store(QUIZ, null); drawQuiz(); scrollTo(0, 0); });
$$('[data-mock]').forEach(b => b.addEventListener('click', () => start(b.dataset.mock)));

function drawResult(focus) {
  const n = quiz.items.length, ok = quiz.items.filter(right).length, pct = Math.round(ok / n * 100);
  $('#mock-score').textContent = `${ok} of ${n} correct, ${pct}%`;
  const by = DATA.domains.map(d => { const list = quiz.items.filter(i => domainOf(BANK[i.q]) === d.id); return { d, n: list.length, ok: list.filter(right).length }; }).filter(x => x.n);
  const weak = by.filter(x => x.ok / x.n < .65).map(x => nameOf(x.d.id));
  $('#mock-advice').textContent = quiz.kind === 'full'
    ? (pct >= 80 && !weak.length ? 'Go: you cleared the plan\'s bar of 80% overall and 65% in every domain.' : `Not yet: the plan's bar is 80% overall and 65% in every domain.${weak.length ? ` Repair ${weak.join(', ')}.` : ''}`)
    : weak.length ? `Start with ${weak.join(', ')}.` : 'No domain fell under 65%.';
  $('#mock-by').replaceChildren(...by.flatMap(({ d, n, ok }) => {
    const bar = el('div', { className: 'bar' }, el('i')); bar.firstChild.style.width = ok / n * 100 + '%';
    return [el('span', {}, nameOf(d.id)), bar, el('span', {}, `${ok} of ${n}`)];
  }));
  $('#mock-review').replaceChildren(...[...quiz.items].sort((a, b) => right(a) - right(b)).map(item => {
    const q = BANK[item.q], good = right(item);
    const box = el('details', { className: 'more', open: !good }, el('summary', {}, `${good ? 'Correct' : item.pick.length ? 'Wrong' : 'Not answered'}${item.flag ? ', flagged' : ''}: ${q.o} ${DATA.objectives.find(o => o.id === q.o).title}`));
    const body = el('div', { className: 'body' }, el('p', {}, q.q));
    if (q.art) body.append(el('pre', {}, q.art));
    body.append(el('ul', { className: 'marks' }, ...item.order.map(i => {
      const li = el('li', { className: i < q.a.length ? 'yes' : item.pick.includes(i) ? 'no' : '' }, text(q, i));
      if (item.pick.includes(i)) li.append(el('b', {}, ' (your answer)'));
      return li;
    })), el('p', {}, q.why), el('p', {}, el('a', { href: '#o' + q.o.replace('.', '-') }, 'Open the notes and further reading')));
    box.append(body); return box;
  }));
  if (focus) $('#mock-score').focus({ preventScroll: true });
}

/* ---------- seven-day plan ---------- */
const WEEK = 'ccar-p-week-v1';
let week = store(WEEK);
if (!week || typeof week !== 'object' || typeof week.done !== 'object') week = { start: '', done: {} };
week.done ||= {};
const days = $$('.day');
function drawWeek() {
  const first = /^\d{4}-\d\d-\d\d$/.test(week.start) ? new Date(week.start + 'T12:00') : null;
  const fmt = d => d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });
  const at = n => { const d = new Date(first); d.setDate(d.getDate() + n); return d; };
  let total = 0, finished = 0, current = null;
  days.forEach((day, n) => {
    const boxes = $$('input', day);
    boxes.forEach(b => { b.checked = week.done[b.dataset.w] === true; });
    const done = boxes.filter(b => b.checked).length;
    total += boxes.length; finished += done;
    day.classList.toggle('finished', done === boxes.length);
    if (done < boxes.length && current === null) current = n;
    $('.date', day).textContent = first ? fmt(at(n)) : '';
    $('.left', day).textContent = done === boxes.length ? 'Done' : `${done} of ${boxes.length} done`;
  });
  $('#week-start').value = first ? week.start : '';
  $('#week-line').textContent = (first ? `Exam from ${fmt(at(7))}. ` : 'Pick a start date to put days on the plan. ') + (current === null ? 'All seven days are done.' : `You are on day ${current + 1}, with ${finished} of ${total} steps done.`);
  return current;
}
$('#week-start').addEventListener('change', e => { week.start = e.target.value; store(WEEK, week); drawWeek(); });
$('#week-today').addEventListener('click', () => { week.start = today(); store(WEEK, week); drawWeek(); });
$('#week').addEventListener('change', e => { const w = e.target.dataset.w; if (w) { week.done[w] = e.target.checked; store(WEEK, week); drawWeek(); } });
const now = drawWeek();
if (now !== null && days[now]) days.forEach((d, i) => { d.open = i === now; });

/* ---------- run a recipe in the page ---------- */
const PY = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';
const WORKER = `
let ready;
onmessage = async ({ data }) => {
  const say = line => postMessage({ line });
  try {
    ready ||= (async () => { importScripts(data.base + 'pyodide.js'); return loadPyodide({ indexURL: data.base }); })();
    const py = await ready;
    postMessage({ running: true });
    py.setStdout({ batched: say }); py.setStderr({ batched: say });
    py.FS.writeFile('_kit.py', data.kit);
    py.globals.set('SOURCE', data.code);
    const code = await py.runPythonAsync(\`
import sys, traceback
sys.argv = ['recipe.py']
if '' not in sys.path: sys.path.insert(0, '')
sys.modules.pop('_kit', None)
def _go(source):
    try:
        exec(compile(source, 'recipe.py', 'exec'), {'__name__': '__main__'})
    except SystemExit as stop:
        if stop.code: print(stop.code)
        return 1 if stop.code else 0
    except BaseException:
        kind, error, tb = sys.exc_info()
        traceback.print_exception(kind, error, tb.tb_next)
        return 1
    return 0
_go(SOURCE)
\`);
    postMessage({ exit: code });
  } catch (error) { postMessage({ broken: String(error) }); }
};`;
let worker = null, active = null;
function stop(message) {
  worker?.terminate(); worker = null;
  if (active) { active.status.textContent = message; active.run.disabled = false; active.halt.hidden = true; active = null; }
}
function run(panel) {
  if (active) stop('Stopped.');
  if (!worker) {
    try { worker = new Worker(URL.createObjectURL(new Blob([WORKER], { type: 'text/javascript' }))); } catch { panel.status.textContent = panel.offline; return; }
    worker.onmessage = ({ data }) => {
      if (!active) return;
      const p = active;
      if (data.running) p.status.textContent = 'Running.';
      if (data.line !== undefined) p.out.textContent += data.line + '\n';
      if (data.broken) stop(p.offline);
      if (data.exit !== undefined) {
        p.run.disabled = false; p.halt.hidden = true; active = null;
        p.status.textContent = data.exit ? 'A check failed. Read the last line, then fix the code or your prediction.' : 'Every check passed. Recipe marked as run.';
        if (!data.exit) { const v = of(p.id); v.lab = true; v.updated = today(); save(); }
      }
    };
    worker.onerror = e => { e.preventDefault(); stop(active?.offline || ''); };
  }
  active = panel; panel.out.textContent = ''; panel.run.disabled = true; panel.halt.hidden = false;
  panel.status.textContent = 'Starting Python. The first run downloads about 12 MB.';
  worker.postMessage({ base: PY, kit: DATA.kit, code: panel.code.value });
}
document.addEventListener('click', e => {
  const b = e.target.closest('[data-run]');
  if (!b) return;
  const box = b.closest('.code'), pre = $('pre', box), original = pre.textContent + '\n', output = box.parentElement.querySelector('.printed');
  const id = b.dataset.run, key = 'ccar-p-code-' + id;
  const code = el('textarea', { className: 'editor', spellcheck: false, value: typeof store(key) === 'string' ? store(key) : original });
  code.setAttribute('aria-label', `Code for recipe ${id}`); code.setAttribute('autocapitalize', 'off');
  code.rows = Math.min(26, original.split('\n').length);
  const status = el('p', { className: 'status' }); status.setAttribute('role', 'status');
  const runB = el('button', { type: 'button', textContent: 'Run', className: 'go' }), halt = el('button', { type: 'button', textContent: 'Stop', hidden: true }), back = el('button', { type: 'button', textContent: 'Restore original' });
  const panel = { id, code, out: output, run: runB, halt, status, offline: `Python couldn't start here. Run it on your computer: python recipes/${b.dataset.file}` };
  code.addEventListener('input', () => store(key, code.value === original ? null : code.value));
  code.addEventListener('keydown', ev => { if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); run(panel); } });
  runB.addEventListener('click', () => run(panel));
  halt.addEventListener('click', () => stop('Stopped.'));
  back.addEventListener('click', () => { code.value = original; store(key, null); status.textContent = 'Original code restored.'; });
  pre.replaceWith(code); b.parentElement.replaceChildren(runB, halt, back); box.append(status);
  run(panel);
});
drawQuiz();
}
