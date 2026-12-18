// The design model: checks that it is consistent and reacts the way the page says it does.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const E = createRequire(import.meta.url)('../hub/site/engine.js');
const labs = JSON.parse(readFileSync(new URL('../hub/labs/results.json', import.meta.url)));

test('retrieval figures are the measured ones', () => {
  const lab = n => labs.rag.options.find(o => o.name === n).m;
  for (const [key, name] of [['keyword', 'Keyword, top 10'], ['vector', 'Vector, top 10'], ['summary', 'Vector, top 20, summaries']]) {
    assert.ok(Math.abs(E.RAG[key][0] - lab(name).recall / 100) < 1e-9); assert.equal(E.RAG[key][1], lab(name).tokens);
  }
  assert.equal(E.SYSTEMS.support.corpus, lab('Whole corpus').tokens);
});

test('every design adds up', () => {
  for (const S of Object.values(E.SYSTEMS)) for (const v of Object.keys(E.VENDORS)) for (const { d, r } of E.every(S, v)) {
    const lost = Object.values(r.why).reduce((a, b) => a + b, 0);
    assert.ok(Math.abs(r.right / 100 * S.volume + lost - S.volume) < 1e-6 * S.volume);
    assert.ok(Math.abs(r.bill + r.review + r.repair + r.damage - r.total) < 1e-6 * r.total);
    assert.ok(Object.values(r).every(x => typeof x === 'object' || (Number.isFinite(x) && x >= 0)), JSON.stringify(d));
  }
});

test('nothing beats a design on the frontier', () => {
  const all = E.every(E.SYSTEMS.support, 'claude'), front = E.frontier(all, 'bill', 'right');
  assert.ok(front.length > 5);
  for (const f of front) assert.ok(!all.some(p => p.r.bill <= f.r.bill && p.r.right > f.r.right + 1e-9 || p.r.bill < f.r.bill - 1e-9 && p.r.right >= f.r.right));
});

test('controls do what they are for', () => {
  const S = E.SYSTEMS.invoices, run = change => E.run(S, { ...E.FIRST, ...change }, 'claude');
  assert.equal(run({ actions: 'key' }).twice, 0);
  assert.ok(run({ actions: 'check' }).wrong < run({ actions: 'key' }).wrong);
  assert.ok(run({ guard: 'split' }).hostile < run({ guard: 'filter' }).hostile);
  assert.ok(run({ model: 'cascade' }).bill < run({ model: 'l' }).bill);
  assert.ok(E.run(S, E.FIRST, 'google').bill !== run({}).bill);
});

test('documents larger than a context window are refused', () => assert.equal(E.run(E.SYSTEMS.disputes, { ...E.FIRST, retrieval: 'whole' }, 'claude'), null));

test('a one-call task costs what the price list says', () => {
  const S = { ...E.SYSTEMS.support, volume: 1, turns: 1, chat: false, fixed: 0, user: 1e6, tool: 0, out: 1e6, docNeed: 0, unusual: 0, acts: 0, hostile: 0 };
  assert.ok(Math.abs(E.run(S, { ...E.FIRST, flow: 'workflow', model: 'm', retrieval: 'none' }, 'claude').bill - 12) < 1e-9);
});
