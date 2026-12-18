// Figure kit from the blueprint-figure skill (MIT, Rohit Ghumare), with `rect`, `line`, `note`,
// `chip`, `mark` and `path` added, and a timeline that follows the motion-figure skill.
// A motion figure plays once. Without animation it shows its last frame, which is the whole picture.
const WIDTH = 640;
const MAX_HEIGHT = 760;
const MIN_FONT = 11;
const MONO = 0.6;
const SERIF = 0.54;
const SERIF_FONT = 'Hanken Grotesk, Helvetica, Arial, sans-serif';
const ASCENT = 0.78;
const DESCENT = 0.22;

const TOKENS = {
  paper: '#fafaf5',
  panel: '#f3f1e8',
  'panel-edge': '#e4e1d4',
  ink: '#1a1a1a',
  'ink-soft': '#4a4a4a',
  'ink-mute': '#6f6f6a',
  'grey-ink': '#5e5e59', 'grey-fill': '#ecebe3',
  'blue-ink': '#2f5d9a', 'blue-fill': '#e6edf6',
  'teal-ink': '#18696a', 'teal-fill': '#e1efee',
  'violet-ink': '#5b4fa3', 'violet-fill': '#ebe8f5',
  'green-ink': '#336b40', 'green-fill': '#e5f0e4',
  'amber-ink': '#85590c', 'amber-fill': '#f5ecd9',
  'plum-ink': '#8a3d72', 'plum-fill': '#f4e6ef',
  'olive-ink': '#515f26', 'olive-fill': '#eef0dc',
  'indigo-ink': '#4b4f9e', 'indigo-fill': '#e9e9f6',
  'rose-ink': '#b0344d', 'rose-fill': '#f7e4e7',
};
const NEUTRALS = ['ink', 'ink-soft', 'ink-mute', 'paper', 'panel', 'panel-edge'];
const DASH = { solid: null, dashed: '5 4', dotted: '1.5 3.5' };
const STYLES = {
  call: ['ink', 'solid'],
  reply: ['ink', 'dashed'],
  write: ['teal', 'solid'],
  state: ['amber', 'dashed'],
  model: ['plum', 'solid'],
  effect: ['olive', 'dashed'],
  event: ['indigo', 'dotted'],
  fail: ['rose', 'dashed'],
};

const color = name => {
  if (!TOKENS[name]) throw new Error(`unknown token ${name}`);
  return `var(--m-${name}, ${TOKENS[name]})`;
};
const ink = hue => color(NEUTRALS.includes(hue) ? hue : `${hue}-ink`);
const fill = hue => color(NEUTRALS.includes(hue) ? hue : `${hue}-fill`);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const attrs = map => Object.entries(map).filter(([, v]) => v !== undefined && v !== null).map(([k, v]) => ` ${k}="${esc(v)}"`).join('');
const measure = (text, size, serif, spacing = 0) => {
  const n = Array.from(String(text)).length;
  return n * size * (serif ? SERIF : MONO) + Math.max(0, n - 1) * spacing;
};

const num = v => +v.toFixed(3);
const EASE = '0.23 1 0.32 1';

export function figure(id, { height, title, desc, ground }, draw) {
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(id)) throw new Error(`bad id ${id}`);
  if (height > MAX_HEIGHT) throw new Error(`${id}: height ${height} is above ${MAX_HEIGHT}`);
  if (!title || !desc || desc.length < 40) throw new Error(`${id}: a title and a desc of at least 40 characters are required`);
  const out = [];
  const heads = new Set();
  let end = 0, clips = 0;
  /* `values` are reached at `times`, in seconds from the start of the figure */
  const track = (name, values, times, { type, ease = true } = {}) => {
    const dur = times.at(-1); end = Math.max(end, dur);
    return `<animate${type ? 'Transform' : ''}${attrs({ attributeName: name, type, values: values.join(';'), keyTimes: times.map(t => num(t / dur)).join(';'), dur: `${num(dur)}s`, begin: '0s', fill: 'freeze', calcMode: ease ? 'spline' : undefined, keySplines: ease ? values.slice(1).map((v, i) => v === values[i] ? '0 0 1 1' : EASE).join(';') : undefined })}/>`;
  };
  const group = (anim, fn, base = {}) => { const i = out.length; fn(); const inner = out.splice(i); out.push(`<g${attrs(base)}>${anim}`, ...inner, '</g>'); };

  const f = {
    text(x, y, content, o = {}) {
      const size = o.size || 12;
      const anchor = o.anchor || 'start';
      const w = measure(content, size, o.serif, o.spacing);
      const left = anchor === 'middle' ? x - w / 2 : anchor === 'end' ? x - w : x;
      if (size < MIN_FONT) throw new Error(`${id}: "${content}" is ${size} units, minimum ${MIN_FONT}`);
      if (/…|\.\.\./.test(content)) throw new Error(`${id}: no ellipsis in "${content}"`);
      if (o.max && w > o.max) throw new Error(`${id}: "${content}" is ${Math.ceil(w)} wide, max ${o.max}`);
      if (left < 1 || left + w > WIDTH - 1 || y - ASCENT * size < 1 || y + DESCENT * size > height - 1) throw new Error(`${id}: "${content}" runs outside the figure`);
      if (o.knock) out.push(`<rect${attrs({ class: 'm-knock', x: left - 3, y: y - ASCENT * size - 2, width: w + 6, height: size + 4, fill: color('panel') })}/>`);
      out.push(`<text${attrs({
        x, y, 'font-size': size,
        'text-anchor': anchor === 'start' ? undefined : anchor,
        'font-weight': o.weight,
        'letter-spacing': o.spacing,
        class: o.serif ? 'm-serif' : undefined,
        'font-family': o.serif ? SERIF_FONT : undefined,
        fill: o.hue ? ink(o.hue) : undefined,
      })}>${esc(content)}</text>`);
    },
    kicker(x, y, content) {
      f.text(x, y, String(content).toUpperCase(), { size: 11, spacing: 1.2, hue: 'ink-mute' });
    },
    box({ x, y, w, h, hue = 'grey', title: t, sub, dash, center }) {
      const left = center ? x - w / 2 : x;
      out.push(`<rect${attrs({ x: left, y, width: w, height: h, fill: fill(hue), stroke: ink(hue), 'stroke-dasharray': dash ? DASH[dash] : undefined })}/>`);
      const cx = left + w / 2;
      const inner = w - 12;
      if (sub) {
        f.text(cx, y + h / 2 - 2, t, { size: 12.5, weight: 700, anchor: 'middle', max: inner });
        f.text(cx, y + h / 2 + 12, sub, { size: 11, serif: true, hue: 'ink-soft', anchor: 'middle', max: inner });
      } else {
        f.text(cx, y + h / 2 + 4.5, t, { size: 12.5, weight: 700, anchor: 'middle', max: inner });
      }
      return { x: left, y, w, h, cx, cy: y + h / 2 };
    },
    rect(x, y, w, h, { hue = 'grey', dash, paper } = {}) {
      out.push(`<rect${attrs({ x, y, width: w, height: h, fill: paper ? color('paper') : 'none', stroke: ink(hue), 'stroke-dasharray': dash ? DASH[dash] : undefined })}/>`);
    },
    line(x1, y1, x2, y2, hue = 'ink-mute', dash) {
      out.push(`<line${attrs({ x1, y1, x2, y2, stroke: ink(hue), 'stroke-width': 1.2, 'stroke-dasharray': dash ? DASH[dash] : undefined })}/>`);
    },
    note(x, y, content, o = {}) {
      f.text(x, y, content, { size: 11, serif: true, hue: 'ink-soft', ...o });
    },
    /* a small box with one line of text in the text face */
    chip(x, y, w, h, hue, content, o = {}) {
      out.push(`<rect${attrs({ x, y, width: w, height: h, fill: o.bare ? color('panel') : fill(hue), stroke: ink(hue), 'stroke-dasharray': o.dash ? DASH[o.dash] : undefined })}/>`);
      if (content) f.text(x + w / 2, y + h / 2 + 4, content, { size: 11.5, serif: true, anchor: 'middle', max: w - 6, hue: o.ink });
    },
    /* a drawn tick or cross */
    mark(x, y, good, hue = good ? 'green' : 'rose') {
      f.path(good ? `M${x - 6} ${y} l4 5 l8 -10` : `M${x - 5} ${y - 5} l10 10 m0 -10 l-10 10`, { stroke: hue, width: 2.2 });
    },
    path(d, { stroke, fill: area, width = 1.6, dash, draw } = {}) {
      const line = attrs({ d, fill: area ? fill(area) : 'none', stroke: stroke ? ink(stroke) : undefined, 'stroke-width': stroke ? width : undefined, 'stroke-dasharray': draw ? 1 : dash ? DASH[dash] : undefined, pathLength: draw ? 1 : undefined });
      out.push(draw ? `<path${line}>${track('stroke-dashoffset', [1, 1, 0], [0, draw[0], draw[0] + draw[1]], { ease: false })}</path>` : `<path${line}/>`);
    },

    /* the timeline: all times are seconds from the start */
    at(t, fn) { group(track('opacity', [0, 0, 1], [0, t, t + .4]), fn); },
    until(t, fn, from = 0) { group(from ? track('opacity', [0, 0, 1, 1, 0], [0, from, from + .4, t, t + .25]) : track('opacity', [1, 1, 0], [0, t, t + .25]), fn, { opacity: 0 }); },
    slide(t, dx, dy, fn, d = .7) { group(track('transform', [`${dx} ${dy}`, `${dx} ${dy}`, '0 0'], [0, t, t + d], { type: 'translate' }), fn); },
    dot(t, d, points, hue = 'blue') {
      end = Math.max(end, t + d + .2);
      out.push(`<circle${attrs({ r: 5.5, fill: ink(hue), opacity: 0 })}>${track('opacity', [0, 0, 1, 1, 0], [0, t, t + .08, t + d, t + d + .15], { ease: false })}<animateMotion${attrs({ path: points.map(([x, y], i) => `${i ? 'L' : 'M'}${x} ${y}`).join(' '), begin: `${num(t)}s`, dur: `${num(d)}s`, fill: 'freeze', calcMode: 'linear' })}/></circle>`);
    },
    bar(x, y, w, h, hue, t, d = .6) {
      out.push(`<rect${attrs({ x, y, width: w, height: h, fill: fill(hue), stroke: ink(hue) })}>${track('width', [0, 0, w], [0, t, t + d])}</rect>`);
    },
    /* uncover from left to right */
    wipe(t, d, x, y, w, h, fn) {
      const name = `${id}-clip-${++clips}`, i = out.length; fn(); const inner = out.splice(i);
      out.push(`<clipPath id="${name}"><rect${attrs({ x, y, width: w, height: h })}>${track('width', [0, 0, w], [0, t, t + d], { ease: false })}</rect></clipPath>`, `<g clip-path="url(#${name})">`, ...inner, '</g>');
    },
    lifeline(x, y1, y2) {
      out.push(`<line${attrs({ x1: x, y1, x2: x, y2, stroke: color('ink-mute'), 'stroke-width': 1, 'stroke-dasharray': '2 3' })}/>`);
    },
    step(x, y, n) {
      out.push(`<circle${attrs({ cx: x, cy: y, r: 9, fill: color('paper'), stroke: color('ink'), 'stroke-width': 1 })}/>`);
      f.text(x, y + 4, String(n), { size: 11, anchor: 'middle' });
    },
    arrow([x1, y1], [x2, y2], { style = 'call', label, note } = {}) {
      const [hue, dash] = STYLES[style];
      heads.add(hue);
      out.push(`<line${attrs({
        x1, y1, x2, y2, stroke: ink(hue), 'stroke-width': 1.2,
        'stroke-dasharray': DASH[dash] || undefined,
        'stroke-linecap': dash === 'dotted' ? 'round' : undefined,
        'marker-end': `url(#${id}-head-${hue})`,
      })}/>`);
      const mx = (x1 + x2) / 2;
      const my = (y1 + y2) / 2;
      if (label) f.text(mx, my - 6, label, { size: 11.5, anchor: 'middle', hue: hue === 'ink' ? undefined : hue, knock: true });
      if (note) f.text(mx, my + 15, note, { size: 11, serif: true, hue: 'ink-soft', anchor: 'middle', knock: true });
    },
  };

  draw(f);
  const defs = [...heads].map(hue => `<marker id="${id}-head-${hue}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="${ink(hue)}"/></marker>`);
  const svg = [
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${WIDTH} ${height}" role="img"${end ? ` data-seconds="${num(end)}"` : ''} aria-labelledby="${id}-title ${id}-desc" font-family="JetBrains Mono, ui-monospace, monospace" fill="${color('ink')}">`,
    `  <title id="${id}-title">${esc(title)}</title>`,
    `  <desc id="${id}-desc">${esc(desc)}</desc>`,
    defs.length ? `  <defs>${defs.join('')}</defs>` : null,
    ground ? `  <rect width="${WIDTH}" height="${height}" fill="${color('panel')}"/>` : null,
    ...out.map(line => `  ${line}`),
    '</svg>',
    '',
  ].filter(line => line !== null).join('\n');
  if (Buffer.byteLength(svg) > 40 * 1024) throw new Error(`${id}: SVG is larger than 40 KB`);
  return svg;
}

