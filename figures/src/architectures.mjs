// The seven agent architectures, in motion. Run: node figures/src/architectures.mjs
//
// The examples come from Anthropic's cookbook notebooks (patterns/agents) and from "Building effective agents".
// Hues are the ones in build.mjs: violet = Claude, blue = your code, teal = durable state, amber = lifecycle,
// rose = failure, grey = outside, green = accepted, indigo = untrusted content.
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { figure } from './kit.mjs';

const OUT = join(dirname(fileURLToPath(import.meta.url)), '..');
const shape = (id, height, title, desc, draw) => writeFileSync(join(OUT, `shape-${id}.svg`), figure(`shape-${id}`, { height, title, desc, ground: true }, draw));
const D = .45;   // seconds for one hop

shape('augmented', 268, 'One model with retrieval, tools and memory',
  'A question reaches Claude. Claude asks retrieval for a document, calls a tool, and reads memory, each going out and back. Then it gives one answer. There is a single model in the middle and no other model call is planned.',
  f => {
    f.box({ x: 20, y: 34, w: 124, h: 50, hue: 'grey', title: 'question' }); f.box({ x: 250, y: 26, w: 140, h: 66, hue: 'violet', title: 'Claude', sub: 'decides what it needs' }); f.box({ x: 496, y: 34, w: 124, h: 50, hue: 'green', title: 'answer' });
    f.arrow([144, 59], [249, 59]); f.dot(.3, D, [[144, 59], [250, 59]], 'ink');
    [['retrieval', 'finds the passage', 'teal', 100, 280], ['tools', 'look up or act', 'blue', 320, 320], ['memory', 'keeps the facts', 'teal', 540, 360]].forEach(([t, sub, hue, x, from], i) => {
      f.box({ x: x - 80, y: 188, w: 160, h: 50, hue, title: t, sub });
      const a = [from - 8, 92], b = [x - 8, 187], c = [x + 8, 188], d = [from + 8, 93];
      f.arrow(a, b); f.arrow(c, d, { style: 'reply' });
      const t0 = 1 + i * 1.1; f.dot(t0, D, [a, b], 'violet'); f.dot(t0 + .5, D, [c, d], hue);
    });
    f.arrow([390, 59], [495, 59]); f.dot(4.4, D, [[390, 59], [496, 59]], 'green');
  });

shape('chain', 250, 'Four fixed steps with a gate after the first',
  'A quarterly report goes through four model calls in a fixed order: extract the numbers, convert them to percentages, sort them, and format a table. After the first call, code checks the result at a gate. A good result goes on. A bad one stops early.',
  f => {
    const steps = [['report', '', 'grey', 20, 70], ['extract', 'the numbers', 'violet', 112, 90], ['gate', 'code checks', 'blue', 224, 84], ['convert', 'to percent', 'violet', 330, 82], ['sort', 'high to low', 'violet', 434, 82], ['format', 'as a table', 'violet', 538, 82]];
    const out = [null, '92 points', null, '92%', '92, 87, 78', 'a table'];
    steps.forEach(([t, sub, hue, x, w], i) => {
      f.box({ x, y: 40, w, h: 50, hue, title: t, sub: sub || undefined });
      if (i) { const p = steps[i - 1]; f.arrow([p[3] + p[4], 65], [x - 1, 65]); f.dot(.3 + (i - 1) * .9, .4, [[p[3] + p[4] - 10, 65], [x + 10, 65]], i === 2 ? 'blue' : 'ink'); }
      if (out[i]) { const cw = Math.max(w, 0), cx = x + w / 2 - cw / 2; f.at(.9 + (i - 1) * .9, () => { f.line(x + w / 2, 90, x + w / 2, 118, 'ink-mute', 'dashed'); f.chip(cx, 118, cw, 30, 'grey', out[i]); }); }
    });
    f.arrow([266, 90], [266, 185], { style: 'fail' }); f.box({ x: 206, y: 186, w: 120, h: 44, hue: 'rose', title: 'stop early', sub: 'or repeat the step', dash: 'dashed' });
    f.note(344, 212, 'Each call reads the result before it.');
  });

shape('route', 282, 'Three tickets go to three different specialists',
  'Three support tickets arrive. One classifying call reads each ticket and picks a route. An unexpected charge goes to billing, a failed login goes to account, and an export question goes to product. The technical route stays unused. Each route has its own prompt.',
  f => {
    const rows = [['Unexpected charge', 0], ["Can't access account", 2], ['How to export data?', 3]], ends = ['billing', 'technical', 'account', 'product'];
    f.kicker(20, 20, 'tickets'); f.kicker(252, 20, 'one call'); f.kicker(470, 20, 'specialists');
    f.box({ x: 252, y: 104, w: 120, h: 70, hue: 'violet', title: 'classify', sub: 'names one route' });
    ends.forEach((t, i) => { f.box({ x: 470, y: 32 + i * 62, w: 150, h: 44, hue: 'violet', title: t, dash: i === 1 ? 'dashed' : undefined }); f.line(372, 139, 470, 54 + i * 62, 'panel-edge'); });
    rows.forEach(([t, to], i) => {
      const y = 70 + i * 70, hue = ['amber', 'teal', 'blue'][i], t0 = .3 + i * 1.4;
      f.chip(20, y - 18, 160, 36, hue, t); f.arrow([180, y], [251, 125 + i * 14]);
      f.dot(t0, D, [[180, y], [252, 125 + i * 14]], hue); f.dot(t0 + .6, D, [[372, 139], [470, 54 + to * 62]], hue);
      f.at(t0 + .9, () => f.arrow([372, 139], [469, 54 + to * 62], { style: ['state', 'write', 'call'][i] }));
    });
    f.note(20, 270, 'A wrong label sends the ticket to the wrong specialist, however good that specialist is.');
  });

shape('parallel', 378, 'Two ways to run calls at the same time',
  'Top, sectioning: one market change is analysed for customers, employees, investors and suppliers in four calls at the same time, and code joins the four results. Bottom, voting: three calls review the same code. Two say unsafe and one says safe, so code flags it.',
  f => {
    const lane = (y, name, input, sub, kids, join, joinSub, t, gap, tone) => {
      f.kicker(20, y + 12, name); const mid = y + 24 + (kids.length * gap - 8) / 2;
      f.box({ x: 20, y: mid - 24, w: 130, h: 48, hue: 'grey', title: input, sub }); const end = () => f.box({ x: 496, y: mid - 26, w: 124, h: 52, hue: tone || 'blue', title: join, sub: joinSub }); if (tone) f.at(t + 1.7, end); else end();
      kids.forEach(([k, verdict, hue], i) => {
        const cy = y + 24 + i * gap + (gap - 8) / 2;
        f.box({ x: 236, y: cy - (gap - 8) / 2, w: 170, h: gap - 8, hue: 'violet', title: k }); f.arrow([150, mid], [235, cy]); f.dot(t, D, [[150, mid], [236, cy]], 'ink');
        f.arrow([406, cy], [495, mid]); f.dot(t + 1 + i * .12, D, [[406, cy], [496, mid]], hue || 'violet');
        if (verdict) f.at(t + .9 + i * .12, () => f.text(398, cy + 4, verdict, { size: 11, anchor: 'end', hue }));
      });
    };
    lane(8, 'sectioning: different parts', 'market change', 'one event', [['customers'], ['employees'], ['investors'], ['suppliers']], 'join', 'your code', .3, 40);
    f.line(20, 206, 620, 206, 'panel-edge');
    lane(216, 'voting: same question', 'code change', 'is it unsafe?', [['review 1', 'unsafe', 'rose'], ['review 2', 'safe', 'green'], ['review 3', 'unsafe', 'rose']], '2 of 3', 'flag it', 2.6, 44, 'rose');
  });

shape('orchestrator', 338, 'The lead decides how many workers it needs',
  'Two requests reach a lead agent. For a simple fact it starts one worker with 3 to 10 tool calls. For a comparison it starts three workers, one for each option, with 10 to 15 calls each. The workers return their findings and the lead combines them into one answer.',
  f => {
    const run = (y, h, ask, sub, workers, each, t) => {
      const mid = y + h / 2;
      f.box({ x: 20, y: mid - 24, w: 130, h: 48, hue: 'grey', title: ask, sub }); f.box({ x: 178, y: mid - 28, w: 100, h: 56, hue: 'violet', title: 'lead', sub: 'plans' }); f.box({ x: 520, y: mid - 28, w: 100, h: 56, hue: 'violet', title: 'lead', sub: 'combines' });
      f.arrow([150, mid], [177, mid]); f.dot(t, .3, [[150, mid], [178, mid]], 'ink');
      workers.forEach((w, i) => { const cy = y + (i + .5) * h / workers.length; f.at(t + .7 + i * .15, () => { f.box({ x: 326, y: cy - 22, w: 146, h: 44, hue: 'violet', title: w, sub: each }); f.arrow([278, mid], [325, cy]); f.arrow([472, cy], [519, mid], { style: 'reply' }); }); f.dot(t + 1.8 + i * .35, D, [[472, cy], [520, mid]], 'teal'); });
    };
    f.kicker(20, 20, 'request'); f.kicker(326, 20, 'workers, chosen at run time');
    run(34, 56, 'a simple fact', 'who, when, how many', ['one worker'], '3 to 10 tool calls', .3);
    f.line(20, 104, 620, 104, 'panel-edge');
    run(116, 174, 'a comparison', 'three options', ['option A', 'option B', 'option C'], '10 to 15 calls each', 3);
    f.note(20, 326, 'Workers see only their own task. The lead waits for the slowest one.');
  });

shape('evaluator', 306, 'A draft is sent back once, then passes',
  'A generator writes a stack with a getMin function. An evaluator checks it against clear criteria. In round 1 getMin scans every item, so the verdict is NEEDS_IMPROVEMENT and the feedback returns to the generator. In round 2 a second stack keeps the minimum, the verdict is PASS, and the result leaves the loop.',
  f => {
    f.box({ x: 20, y: 46, w: 96, h: 52, hue: 'grey', title: 'task', sub: 'all in O(1)' }); f.box({ x: 170, y: 40, w: 124, h: 64, hue: 'violet', title: 'generator', sub: 'writes the code' }); f.box({ x: 384, y: 40, w: 124, h: 64, hue: 'violet', title: 'evaluator', sub: 'judges it' }); f.box({ x: 552, y: 46, w: 68, h: 52, hue: 'green', title: 'result' });
    f.arrow([116, 72], [169, 72]); f.arrow([294, 58], [383, 58], { label: 'draft' }); f.arrow([508, 72], [551, 72]);
    f.line(446, 104, 446, 136, 'rose', 'dashed'); f.line(446, 136, 232, 136, 'rose', 'dashed'); f.arrow([232, 136], [232, 105], { style: 'fail' }); f.text(339, 140, 'feedback', { size: 11.5, hue: 'rose', anchor: 'middle', knock: true });
    f.dot(.3, D, [[116, 72], [170, 72]], 'ink'); f.dot(1, D, [[294, 58], [384, 58]], 'violet'); f.dot(2.2, .9, [[446, 104], [446, 136], [232, 136], [232, 104]], 'rose'); f.dot(3.6, D, [[294, 58], [384, 58]], 'violet'); f.dot(4.8, D, [[508, 72], [552, 72]], 'green');
    [['round 1', 'getMin scans every item: O(n)', 'NEEDS_IMPROVEMENT', 'rose', 1.6], ['round 2', 'a second stack keeps the minimum', 'PASS', 'green', 4.2]].forEach(([r, what, verdict, hue, t], i) => f.at(t, () => { const y = 168 + i * 44; f.text(20, y + 22, r, { size: 12, weight: 700 }); f.chip(110, y, 290, 36, 'grey', what); f.box({ x: 414, y, w: 206, h: 36, hue, title: verdict }); }));
    f.note(20, 286, 'Add a limit on rounds. Without one, a judge that is never satisfied never stops.');
  });

shape('agent', 338, 'A model in a loop with tools, until it is done',
  'A goal reaches Claude. While stop_reason is tool_use, your code runs the tool and appends the result, and Claude decides the next step. In the example it runs the tests, reads the file, edits it and runs the tests again. Then stop_reason is end_turn and the answer leaves. A limit on turns or budget can stop the loop from outside.',
  f => {
    f.box({ x: 20, y: 62, w: 92, h: 52, hue: 'grey', title: 'goal', sub: 'fix the test' }); f.box({ x: 166, y: 56, w: 128, h: 64, hue: 'violet', title: 'Claude', sub: 'picks the next step' }); f.box({ x: 404, y: 56, w: 128, h: 64, hue: 'blue', title: 'your code', sub: 'runs the tool' });
    f.arrow([112, 88], [165, 88]); f.arrow([294, 74], [403, 74], { label: 'tool_use' }); f.arrow([404, 104], [295, 104], { style: 'reply', note: 'result' });
    f.line(230, 56, 230, 24); f.line(230, 24, 576, 24); f.arrow([576, 24], [576, 61]); f.text(400, 28, 'end_turn', { size: 11.5, anchor: 'middle', knock: true }); f.box({ x: 544, y: 62, w: 76, h: 52, hue: 'green', title: 'answer' });
    f.dot(.2, .4, [[112, 88], [166, 88]], 'ink');
    f.kicker(20, 160, 'turn'); f.kicker(80, 160, 'Claude asks for'); f.kicker(330, 160, 'what comes back');
    [['run the tests', '1 failed', 'rose'], ['read the file', 'the wrong comparison', 'grey'], ['edit the file', 'saved', 'grey'], ['run the tests', 'all passed', 'green']].forEach(([call, result, hue], i) => {
      const t = .8 + i * 1.2, y = 170 + i * 34; f.dot(t, .4, [[294, 74], [404, 74]], 'violet'); f.dot(t + .5, .4, [[404, 104], [294, 104]], 'blue');
      f.at(t + .2, () => { f.text(24, y + 19, String(i + 1), { size: 12, weight: 700 }); f.chip(80, y, 230, 28, 'violet', call); }); f.at(t + .7, () => f.chip(330, y, 290, 28, hue, result));
    });
    f.dot(5.8, .8, [[230, 56], [230, 24], [576, 24], [576, 62]], 'green');
    f.note(20, 326, 'Nobody planned these four turns. Set max_turns and a budget, so the loop always ends.');
  });
console.log('wrote 7 architecture figures');
