/* The design model behind the system designer. Pure functions, no page access, so node can test it.
   Retrieval figures are measured (labs/lab_rag.py). Other rates are assumptions, listed in ASSUME and shown on the page. */
const ENGINE = (() => {
  /* dollars per million tokens: [input, cached input, output], read 18 December 2026.
     Then, where it applies: [prompt size from which it costs more, times input, times output]. */
  const VENDORS = {
    claude: { name: 'Claude', write: 1.25, s: ['Haiku 5.5', [.10, .01, .50], [100000, 5, 5]], m: ['Sonnet 5.5', [2, .10, 10]], l: ['Opus 5.5', [4, .20, 20]] },
    openai: { name: 'GPT', write: 1.25, s: ['GPT-6 Luna', [.10, .01, .50], [272000, 2, 1.5]], m: ['GPT-6.1 Terra', [1, .05, 5], [272000, 2, 1.5]], l: ['GPT-6.1 Sol', [2, .10, 10], [272000, 2, 1.5]] },
    google: { name: 'Gemini', write: 1, s: ['3.1 Flash-Lite', [.25, .025, 1.5]], m: ['3.8 Flash', [1.5, .15, 7.5]], l: ['3.1 Pro', [2, .20, 12], [200000, 2, 1.5]] }
  };
  const ASSUME = {
    unusual: { workflow: .10, hybrid: .84, agent: .88, team: .86 },   // share of unusual cases each flow handles
    wander: { workflow: .005, hybrid: 0, agent: .06, team: .06 },      // tasks lost because a free-running agent takes a wrong turn
    handoff: .07,                                                     // tasks lost in handoffs between agents
    broad: { workflow: .35, hybrid: .27, agent: .25, team: .05 },      // broad tasks lost because one context can't cover them
    calls: { workflow: 1, hybrid: 1, agent: 1.5, team: 1.6 },          // model calls, against the fixed path
    codeCheck: .97, judge: .80,                                       // how often a check judges an answer correctly
    speed: { s: [.5, 180], m: [.8, 90], l: [1.2, 65] },                // seconds to start, then tokens a second
    duplicate: .03, wrongCall: .02, argCheck: .7, personCatch: .9, reviewShare: .2, reviewMin: 2, blockedMin: 3,
    graded: .2, badReleases: 1                                        // share of live answers graded, bad releases a month
  };
  const DECISIONS = {
    flow: { name: 'Who decides', area: 'flow', options: { workflow: 'Fixed workflow', hybrid: 'Workflow, agent for odd cases', agent: 'One agent', team: 'Lead and workers' } },
    model: { name: 'Model', area: 'models', options: { s: 'Small', m: 'Medium', l: 'Large', cascade: 'Small first, large if a check fails' } },
    context: { name: 'History', area: 'context', options: { full: 'Keep everything', window: 'Last 10 turns', facts: 'Pinned facts, cut in batches' } },
    retrieval: { name: 'Knowledge', area: 'rag', options: { none: 'None', keyword: 'Keyword, 10 passages', vector: 'Vector, 10 passages', summary: 'Vector + summaries, 20', whole: 'Send everything' } },
    actions: { name: 'Actions', area: 'tools', options: { bare: 'Retry on failure', key: 'One key per action', check: 'Key + check in code', person: 'Key + check + person on 20%' } },
    guard: { name: 'Hostile text', area: 'security', options: { prompt: 'A rule in the prompt', filter: 'Rule + filter', split: 'Split reader + limits in code' } },
    release: { name: 'Releases', area: 'ops', options: { direct: 'To everyone, then wait', graded: 'To everyone, graded live', canary: '10% first, graded live' } }
  };
  /* recall and tokens from the retrieval lab */
  const RAG = { none: [0, 0], keyword: [.765, 36973], vector: [.833, 7181], summary: [.918, 17788], whole: [1, 0] };
  const THROUGH = { prompt: .90, filter: .63, split: .0135 }, BLOCKED = { prompt: 0, filter: .03, split: .069 };
  const EXPOSED = { direct: 1.32, graded: .174, canary: .10 };          // hours of full traffic lost to one bad release
  const SYSTEMS = {
    support: { name: 'Support agent', about: 'Answers customers of a payment company in chat, and can refund.', source: 'Customer chat', system: 'Refund API', docs: 'Help and policy pages',
      volume: 60000, turns: 8, chat: true, fixed: 4500, user: 120, tool: 900, out: 250, docNeed: .7, corpus: 214692, unusual: .18, broad: 0, acts: .15, hostile: .002, checkable: .4, skill: { s: .72, m: .87, l: .94 }, fail: 4, incident: 120, hour: 45 },
    invoices: { name: 'Invoice processing', about: 'Reads supplier invoices, checks them and starts the payment.', source: 'Supplier inbox', system: 'Payment API', docs: 'Supplier terms',
      volume: 120000, turns: 4, chat: false, fixed: 3000, user: 2500, tool: 500, out: 300, docNeed: .1, corpus: 60000, unusual: .12, broad: 0, acts: 1, hostile: .0005, checkable: .95, skill: { s: .78, m: .92, l: .97 }, fail: 6, incident: 60, hour: 45 },
    policy: { name: 'Policy assistant', about: 'Answers staff questions from internal policies. It can only read.', source: 'Staff question', system: '', docs: 'Policies and procedures',
      volume: 25000, turns: 3, chat: true, fixed: 1500, user: 80, tool: 200, out: 350, docNeed: 1, corpus: 214692, unusual: .05, broad: .05, acts: 0, hostile: .0005, checkable: .1, skill: { s: .80, m: .91, l: .95 }, fail: 8, incident: 100, hour: 45 },
    disputes: { name: 'Dispute investigator', about: 'Gathers evidence across systems for a chargeback and drafts the case.', source: 'New chargeback', system: 'Dispute system', docs: 'Scheme rules and case history',
      volume: 3000, turns: 40, chat: true, fixed: 8000, user: 60, tool: 3500, out: 500, docNeed: .8, corpus: 1200000, unusual: .35, broad: .5, acts: .2, hostile: .01, checkable: .2, skill: { s: .55, m: .74, l: .88 }, fail: 45, incident: 500, hour: 60 }
  };
  const FIRST = { flow: 'agent', model: 'l', context: 'full', retrieval: 'keyword', actions: 'bare', guard: 'prompt', release: 'direct' };
  const A = ASSUME, KEEP = 10;

  /* tokens for one task: read from cache, sent fresh, written */
  function session(S, calls, mode, docs, carry) {
    const n = Math.max(1, Math.round(calls)), add = S.user + S.tool + S.out;
    let hist = docs, cached = 0, read = 0, fresh = 0, turns = 0, peak = 0;
    for (let i = 0; i < n; i++) {
      read += S.fixed;                                    // instructions and tools stay warm between tasks
      if (!carry) { fresh += S.user + S.tool + (i === 0 ? docs : 0); peak = Math.max(peak, S.fixed + S.user + S.tool + docs); continue; }
      if (mode === 'window' && turns >= KEEP) { hist = add * (KEEP - 1); cached = 0; turns = KEEP - 1; }
      if (mode === 'facts' && turns >= 2 * KEEP) { hist = 600 + add * KEEP; cached = 0; turns = KEEP; }
      read += cached; fresh += hist - cached + S.user + S.tool;
      cached = hist; hist += add; turns++; peak = Math.max(peak, S.fixed + hist);
    }
    return { read, fresh, out: n * S.out, calls: n, peak, carry };
  }
  function price(t, p, write, extra = 0) { return (t.read * p[1] + extra * t.calls * p[1] + t.fresh * p[0] * (t.carry && t.calls > 1 ? write : 1) + t.out * p[2]) / 1e6; }

  function run(S, d, vendor, models) {
    const V = models || VENDORS[vendor], P = { s: V.s[1], m: V.m[1], l: V.l[1] };
    if (d.retrieval === 'whole' && S.corpus > 900000) return null;       // doesn't fit in a context window
    const [recall, docTok] = RAG[d.retrieval], whole = d.retrieval === 'whole' ? S.corpus : 0, u = S.unusual;
    /* model spend for one task at one tier */
    const spend = tier => {
      const one = (calls, carry) => {
        const long = V[tier][2], cost = docs => {
          const x = session(S, calls, d.context, docs, carry), big = long && x.peak + whole > long[0], p = P[tier];
          return price(x, big ? [p[0] * long[1], p[1] * long[1], p[2] * long[2]] : p, V.write, whole);
        };
        return S.docNeed * cost(docTok) + (1 - S.docNeed) * cost(0);
      };
      const t = S.turns;
      if (d.flow === 'workflow') return one(t, S.chat);
      if (d.flow === 'hybrid') return (1 - u) * one(t, S.chat) + u * one(t * A.calls.agent, true) + price({ read: S.fixed, fresh: S.user, out: 20, calls: 1 }, P.s, 1);
      if (d.flow === 'agent') return one(t * A.calls.agent, true);
      return 3 * one(t * A.calls.team / 3, true) + price({ read: S.fixed, fresh: 3000, out: 900, calls: 2 }, P[tier], 1);
    };
    /* what goes wrong, in the order it happens */
    const why = {}; let left = 1;
    const lose = (k, share) => { const x = left * Math.min(1, Math.max(0, share)); why[k] = x; left -= x; };
    lose('unusual', u * (1 - A.unusual[d.flow]));
    lose('broad', S.broad * A.broad[d.flow]);
    lose('passage', S.docNeed * (1 - recall) * .9);
    const gone = Math.max(0, 1 - KEEP / S.turns);
    lose('forgot', d.context === 'full' ? 0 : d.context === 'window' ? gone * .6 : gone * .05);
    lose('wander', d.flow === 'hybrid' ? u * A.wander.agent : A.wander[d.flow]);
    lose('handoff', d.flow === 'team' ? A.handoff : 0);
    let model, right, up = 0;
    if (d.model === 'cascade') {
      const { s, l } = S.skill, rescue = (l - s) / (1 - s), c = S.checkable;
      const path = acc => { const wrongKept = (1 - s) * (1 - acc), sent = s * (1 - acc) + (1 - s) * acc; return [s + (1 - s) * acc * rescue, sent, wrongKept]; };
      const a = path(A.codeCheck), b = path(A.judge);
      right = c * a[0] + (1 - c) * b[0]; up = c * a[1] + (1 - c) * b[1];
      model = spend('s') * (1 + (1 - c) * .4) + up * spend('l');
    } else { right = S.skill[d.model]; model = spend(d.model); }
    lose('model', 1 - right);
    lose('release', A.badReleases * EXPOSED[d.release] / 730);
    /* actions and attacks */
    const did = S.volume * S.acts, checked = d.actions === 'check' || d.actions === 'person', person = S.acts && d.actions === 'person' ? A.reviewShare : 0;
    const twice = did * (d.actions === 'bare' ? A.duplicate : 0);
    const wrong = did * A.wrongCall * (checked ? 1 - A.argCheck : 1) * (1 - person * A.personCatch);
    const hostile = S.volume * S.hostile * THROUGH[d.guard] * (S.acts ? 1 : .1) * (1 - person * A.personCatch);
    const harm = twice + wrong + hostile;
    /* money */
    if (d.guard !== 'prompt') model += price({ read: 800, fresh: S.user + S.tool, out: d.guard === 'split' ? 150 : 5, calls: 1 }, P.s, 1) * (S.chat ? S.turns / 2 : 1);
    if (d.release !== 'direct') model += A.graded * price({ read: 1000, fresh: 2500, out: 100, calls: 1 }, P.m, 1);
    const bill = model * S.volume, blocked = S.volume * BLOCKED[d.guard];
    const review = (did * person * A.reviewMin + blocked * A.blockedMin) / 60 * S.hour;
    const failed = S.volume * (1 - left), repair = failed * S.fail, damage = harm * S.incident;
    /* seconds for one reply */
    const sec = k => A.speed[k][0] + S.out / A.speed[k][1];
    const base = d.model === 'cascade' ? sec('s') * 1.3 + up * sec('l') : sec(d.model);
    const mult = d.flow === 'hybrid' ? 1 - u + u * 1.5 : d.flow === 'team' ? 1.2 : A.calls[d.flow];
    const wait = base * mult + (d.retrieval === 'none' || whole ? 0 : .3) + (d.guard === 'prompt' ? 0 : d.guard === 'filter' ? .4 : .9) + (whole ? 1 : 0);
    const peak = session(S, S.turns * A.calls[d.flow], d.context, docTok, S.chat || d.flow !== 'workflow').peak + whole;
    return { right: 100 * left, bill, total: bill + review + repair + damage, review, repair, damage, harm, twice, wrong, hostile, wait, failed, up, peak, per: bill / S.volume, why: Object.fromEntries(Object.entries(why).map(([k, v]) => [k, v * S.volume])) };
  }
  const keys = Object.keys(DECISIONS);
  function every(S, vendor, models) {
    const out = [], d = {};
    const allowed = k => Object.keys(DECISIONS[k].options).filter(o => k !== 'actions' || S.acts || o === 'bare');   // a read-only system has no actions to protect
    (function next(i) {
      if (i === keys.length) { const r = run(S, d, vendor, models); if (r) out.push({ d: { ...d }, r }); return; }
      for (const o of allowed(keys[i])) { d[keys[i]] = o; next(i + 1); }
    })(0);
    return out;
  }
  const GOAL = { right: 1, bill: -1, total: -1, harm: -1, wait: -1 };     // 1: more is better
  function frontier(list, x, y) {
    const best = [...list].sort((a, b) => GOAL[x] * (b.r[x] - a.r[x]) || GOAL[y] * (b.r[y] - a.r[y])), out = [];
    let top = -Infinity;
    for (const p of best) { const v = GOAL[y] * p.r[y]; if (v > top + 1e-9) { out.push(p); top = v; } }
    return out;
  }
  const fits = (r, lim) => r.right >= lim.right && r.bill <= lim.bill && r.harm <= lim.harm && r.wait <= lim.wait;
  return { VENDORS, ASSUME, DECISIONS, SYSTEMS, FIRST, GOAL, RAG, run, every, frontier, fits, keys };
})();
if (typeof module !== 'undefined') module.exports = ENGINE;
