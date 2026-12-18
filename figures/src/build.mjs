// Builds every blueprint figure. Run: node figures/src/build.mjs
//
// Hue table for this set: violet = Claude and the model, blue = your code and harness,
// teal = durable state, amber = lifecycle and versions, rose = failure,
// grey = outside systems and people, green = accepted, indigo = untrusted content.
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { figure } from './kit.mjs';

const OUT = join(dirname(fileURLToPath(import.meta.url)), '..');
const figures = {};

figures['fig-d1'] = figure('fig-d1', {
  height: 318,
  title: 'Who supplies each layer in three agent runtimes',
  desc: 'Three columns: Messages API loop, Agent SDK, and Managed Agents. Rows are the agent loop, the built-in tools, the sandbox, session state and the model. In the first column you supply everything but the model. In the second the SDK supplies loop and tools. In the third Anthropic supplies all rows.',
}, f => {
  const cols = [['Messages API loop', 'blue'], ['Agent SDK', 'blue'], ['Managed Agents', 'violet']];
  const rows = [
    ['agent loop', ['you write it', 'in the SDK', 'Anthropic']],
    ['built-in tools', ['none', 'in the SDK', 'Anthropic']],
    ['sandbox', ['you host', 'you host', 'Anthropic']],
    ['session state', ['you store', 'you store', 'Anthropic']],
    ['model', ['Anthropic', 'Anthropic', 'Anthropic']],
  ];
  f.kicker(20, 24, 'layer');
  cols.forEach(([t, hue], i) => f.box({ x: 148 + i * 160, y: 8, w: 150, h: 34, hue, title: t }));
  rows.forEach(([name, cells], r) => {
    const y = 58 + r * 50;
    f.text(20, y + 24, name, { size: 12, hue: 'ink-soft' });
    cells.forEach((c, i) => f.box({ x: 148 + i * 160, y, w: 150, h: 40, hue: c === 'Anthropic' ? 'violet' : c === 'none' ? 'grey' : 'blue', title: c, dash: c === 'none' ? 'dashed' : undefined }));
  });
});

figures['fig-d2'] = figure('fig-d2', {
  height: 330,
  title: 'Cache breakpoints in request render order',
  desc: 'A request drawn top to bottom in render order: tools, system, shared manual, conversation history, and the new question. Breakpoints sit after system, after the shared manual and after the history. The question comes last and has no breakpoint. Notes say how often each block changes.',
}, f => {
  const rows = [
    ['tools', 'sorted by name', 'changes with a release', 'teal'],
    ['system', 'frozen text', 'changes with a release', 'teal'],
    ['messages: manual', 'shared document', 'changes every week', 'teal'],
    ['messages: history', 'earlier turns', 'grows every turn', 'amber'],
    ['messages: question', 'date, user, new text', 'different every time', 'grey'],
  ];
  f.kicker(20, 22, 'rendered first');
  f.kicker(420, 22, 'how often it changes');
  rows.forEach(([t, sub, note, hue], i) => {
    const y = 34 + i * 54;
    f.box({ x: 20, y, w: 260, h: 44, hue, title: t, sub });
    f.note(420, y + 26, note);
    if (i >= 1 && i <= 3) {
      f.line(20, y + 49, 296, y + 49, 'rose');
      f.text(302, y + 53, 'breakpoint', { size: 11, hue: 'rose' });
    }
  });
  f.kicker(20, 316, 'rendered last, no breakpoint');
});

figures['fig-d3'] = figure('fig-d3', {
  height: 392,
  title: 'A payment retried with an idempotency key',
  desc: 'Four lifelines: Claude, your tool, the payment API and its key store. Claude calls create_payment for invoice 118. The tool sends the key invoice-118. The API stores it and charges once, but the reply is lost. The tool sends the same key again and the API returns the stored result without a second charge.',
}, f => {
  const lanes = [[92, 'Claude', 'tool_use', 'violet'], [244, 'your tool', 'create_payment', 'blue'], [400, 'payment API', 'outside', 'grey'], [552, 'key store', 'durable', 'teal']];
  for (const [x, title, sub, hue] of lanes) {
    f.box({ x, y: 8, w: 132, h: 40, hue, title, sub, center: true });
    f.lifeline(x, 48, 384);
  }
  const rows = [
    [0, 1, 'call', 'invoice 118', null],
    [1, 2, 'call', 'key invoice-118', null],
    [2, 3, 'write', 'save result', 'one charge'],
    [2, 1, 'fail', 'reply lost', 'timeout'],
    [1, 2, 'call', 'key invoice-118', 'same key again'],
    [2, 1, 'reply', 'saved result', 'no new charge'],
    [1, 0, 'reply', 'tool_result: paid', null],
  ];
  rows.forEach(([a, b, style, label, note], i) => {
    const y = 86 + i * 44;
    f.step(15, y, i + 1);
    const x1 = lanes[a][0], x2 = lanes[b][0];
    f.arrow([x1, y], [x2 + (x2 > x1 ? -1 : 1), y], { style, label, note });
  });
});

figures['fig-d4'] = figure('fig-d4', {
  height: 300,
  title: 'Production failures return to the eval suite',
  desc: 'A loop. A change runs the regression suite. If it passes the gate it is released in steps. Monitoring compares claims with outcomes. A failure is read as a transcript and becomes a new case in the suite. If the gate fails, the change goes back with the failing cases.',
}, f => {
  f.box({ x: 20, y: 40, w: 124, h: 48, hue: 'blue', title: 'change', sub: 'prompt or model' });
  f.box({ x: 186, y: 40, w: 124, h: 48, hue: 'teal', title: 'eval suite', sub: 'cases x trials' });
  f.box({ x: 352, y: 40, w: 110, h: 48, hue: 'amber', title: 'gate', sub: 'above the noise' });
  f.box({ x: 504, y: 40, w: 116, h: 48, hue: 'green', title: 'release', sub: 'shift in steps' });
  f.arrow([144, 64], [185, 64]);
  f.arrow([310, 64], [351, 64]);
  f.arrow([462, 64], [503, 64], { style: 'state' });
  f.line(407, 40, 407, 18, 'rose', 'dashed');
  f.line(407, 18, 82, 18, 'rose', 'dashed');
  f.arrow([82, 18], [82, 39], { style: 'fail' });
  f.text(244, 22, 'failing cases', { size: 11.5, hue: 'rose', anchor: 'middle', knock: true });
  f.box({ x: 504, y: 190, w: 116, h: 48, hue: 'grey', title: 'live traffic', sub: 'real outcomes' });
  f.box({ x: 326, y: 190, w: 136, h: 48, hue: 'rose', title: 'failure', sub: 'claim, no outcome' });
  f.box({ x: 170, y: 190, w: 116, h: 48, hue: 'blue', title: 'read trace', sub: 'find the layer' });
  f.arrow([562, 88], [562, 189]);
  f.arrow([504, 214], [463, 214], { style: 'event' });
  f.arrow([326, 214], [287, 214]);
  f.arrow([248, 190], [248, 89], { style: 'write', label: 'new case' });
  f.note(20, 276, 'Read clockwise from the change. Each customer-facing failure leaves a permanent case.');
});

figures['fig-d5'] = figure('fig-d5', {
  height: 330,
  title: 'Where untrusted content enters and where it is stopped',
  desc: 'On the left four untrusted sources: retrieved document, inbound email, MCP response and third-party Skill. The first three enter through a tool_result block. The Skill is reviewed and pinned before it loads. Claude proposes a tool call. The harness gate checks it and either runs a read, or holds a side effect for a person.',
}, f => {
  f.kicker(20, 22, 'outsiders can write');
  ['document', 'email', 'MCP response'].forEach((t, i) => {
    f.box({ x: 20, y: 34 + i * 48, w: 124, h: 36, hue: 'indigo', title: t });
    f.arrow([144, 52 + i * 48], [185, 100], { style: 'event' });
  });
  f.box({ x: 186, y: 76, w: 118, h: 48, hue: 'indigo', title: 'tool_result', sub: 'data, not orders' });
  f.box({ x: 20, y: 222, w: 124, h: 48, hue: 'indigo', title: 'Skill', sub: 'is instructions' });
  f.box({ x: 186, y: 222, w: 118, h: 48, hue: 'blue', title: 'review', sub: 'read and pin' });
  f.arrow([144, 246], [185, 246], { style: 'event' });
  f.box({ x: 346, y: 76, w: 98, h: 48, hue: 'violet', title: 'Claude', sub: 'proposes' });
  f.arrow([304, 100], [345, 100], { style: 'call' });
  f.line(304, 246, 395, 246, 'ink');
  f.arrow([395, 246], [395, 125]);
  f.box({ x: 498, y: 76, w: 122, h: 48, hue: 'blue', title: 'harness', sub: 'your code decides' });
  f.arrow([444, 100], [497, 100], { style: 'call' });
  f.box({ x: 498, y: 162, w: 122, h: 40, hue: 'green', title: 'read: runs' });
  f.box({ x: 498, y: 222, w: 122, h: 48, hue: 'grey', title: 'side effect', sub: 'held for a person' });
  f.arrow([559, 124], [559, 161]);
  f.line(498, 112, 474, 112, 'rose', 'dashed');
  f.line(474, 112, 474, 246, 'rose', 'dashed');
  f.arrow([474, 246], [497, 246], { style: 'fail' });
  f.note(20, 308, 'The model may be fooled. The harness is the boundary that does not read the email.');
});

figures['fig-d6'] = figure('fig-d6', {
  height: 238,
  title: 'Pinned production version with promotion and rollback',
  desc: 'A timeline with three tracks: versions created, the version production is pinned to, and the eval pass rate. Version 2 is created on day 3 and promoted on day 5. The pass rate falls from 95 to 84 percent on day 7. Production is pinned back to version 1 on the same day. Version 3 passes and is promoted on day 11.',
}, f => {
  const X = d => 90 + d * 43;
  f.kicker(20, 22, 'created');
  [['v1', 0], ['v2', 3], ['v3', 9]].forEach(([v, d]) => f.box({ x: X(d), y: 30, w: 44, h: 28, hue: 'amber', title: v }));
  f.kicker(20, 88, 'pinned');
  [['v1', 0, 5, 'green'], ['v2', 5, 7, 'rose'], ['v1', 7, 11, 'green'], ['v3', 11, 12.2, 'green']].forEach(([v, a, b, hue]) => f.box({ x: X(a), y: 96, w: X(b) - X(a) - 3, h: 32, hue, title: v }));
  f.kicker(20, 158, 'pass');
  [['95%', 0.2], ['95%', 3.2], ['84%', 5.9, 'rose'], ['95%', 8.4], ['96%', 11.1]].forEach(([t, d, hue]) => f.text(X(d), 158, t, { size: 12, hue: hue || undefined }));
  f.line(X(0), 178, 620, 178);
  for (let d = 0; d <= 12; d += 2) { f.line(X(d), 178, X(d), 184); f.text(X(d), 199, String(d), { size: 11, anchor: 'middle' }); }
  f.kicker(20, 199, 'day');
  f.note(20, 226, 'Promotion and rollback change one reviewed number. Creating a version changes nothing.');
});

figures['fig-d7'] = figure('fig-d7', {
  height: 300,
  title: 'How Claude Code settles one tool call',
  desc: 'A Bash call meets four checks. A PreToolUse hook that exits 2 blocks it, while any other error code lets it proceed. A deny rule blocks it in every mode. An allow rule lets it run. Otherwise the permission mode decides: default asks, dontAsk denies, auto sends it to a classifier, bypassPermissions runs it.',
}, f => {
  f.box({ x: 20, y: 34, w: 110, h: 48, hue: 'violet', title: 'tool call', sub: 'Bash(npm test)' });
  f.box({ x: 164, y: 34, w: 110, h: 48, hue: 'blue', title: 'hook', sub: 'PreToolUse' });
  f.box({ x: 308, y: 34, w: 110, h: 48, hue: 'blue', title: 'deny rule', sub: 'any mode' });
  f.box({ x: 452, y: 34, w: 110, h: 48, hue: 'blue', title: 'allow rule', sub: 'exact or prefix' });
  f.arrow([130, 58], [163, 58]);
  f.arrow([274, 58], [307, 58]);
  f.arrow([418, 58], [451, 58]);
  f.box({ x: 164, y: 126, w: 254, h: 36, hue: 'rose', title: 'blocked, with a reason' });
  f.arrow([219, 82], [219, 125], { style: 'fail', label: 'exit 2' });
  f.arrow([363, 82], [363, 125], { style: 'fail', label: 'match' });
  f.arrow([562, 58], [600, 58], { style: 'reply' });
  f.text(590, 48, 'runs', { size: 11.5, hue: 'green', anchor: 'middle' });
  f.rect(12, 200, 616, 64, { hue: 'amber' });
  f.arrow([507, 82], [507, 199], { label: 'no match' });
  f.kicker(20, 190, 'then the permission mode decides');
  [['default', 'asks'], ['dontAsk', 'denies'], ['auto', 'classifier'], ['bypass', 'runs']].forEach(([t, sub], i) => f.box({ x: 20 + i * 152, y: 208, w: 144, h: 48, hue: ['amber', 'amber', 'amber', 'rose'][i], title: t, sub }));
  f.note(20, 286, 'A hook that crashes with exit 1 does not block. Set onFailure to block, and keep deny rules.');
});

figures['fig-arch'] = figure('fig-arch', {
  height: 452,
  title: 'Reference architecture in six layers',
  desc: 'Six stacked layers from top to bottom: people, guardrails, orchestration, model and context, integration, and state. Each layer lists the parts it owns and the control that must exist there. A band on the right for evaluation and tracing spans every layer.',
}, f => {
  const layers = [
    ['people', 'grey', ['requester', 'approver', 'owner'], 'gate the last reversible step'],
    ['guardrails', 'rose', ['input screen', 'tool check', 'output check'], 'enforce in code at the action'],
    ['orchestration', 'blue', ['workflow', 'agent loop', 'subagents'], 'budget, trace ID, checkpoint'],
    ['model and context', 'violet', ['tier, effort', 'cached prefix', 'compaction'], 'stable first, changing last'],
    ['integration', 'indigo', ['MCP', 'direct API', 'retrieval'], 'own token, narrow scope, one key'],
    ['state', 'teal', ['memory', 'system of record', 'audit log'], 'outcomes are checked here'],
  ];
  layers.forEach(([name, hue, parts, control], i) => {
    const y = 14 + i * 72;
    f.rect(20, y, 520, 62, { hue, paper: true });
    f.text(32, y + 19, name, { size: 12.5, weight: 700, hue });
    f.note(528, y + 19, control, { anchor: 'end' });
    parts.forEach((p, k) => f.box({ x: 32 + k * 166, y: y + 28, w: 160, h: 26, hue, title: p }));
  });
  f.rect(556, 14, 64, 422, { hue: 'amber', paper: true });
  ['traces', 'evals', 'cost', 'drift'].forEach((t, i) => f.text(588, 78 + i * 100, t, { size: 12, weight: 700, hue: 'amber', anchor: 'middle' }));
});

mkdirSync(OUT, { recursive: true });
for (const [id, svg] of Object.entries(figures)) writeFileSync(join(OUT, `${id}.svg`), svg);
console.log(`wrote ${Object.keys(figures).length} figures`);
