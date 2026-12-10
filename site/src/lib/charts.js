/* Tiny SVG chart kit. Every chart labels both axes.
   Colours come from CSS variables on the chart's band, so charts follow light/dark mode. */
const NS = 'http://www.w3.org/2000/svg';
const reduced = () => typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
let tip;

function el(tag, attrs, parent) {
  const n = document.createElementNS(NS, tag);
  for (const k in attrs) {
    if (k === 'text') n.textContent = attrs[k];
    else n.setAttribute(k, attrs[k]);
  }
  if (parent) parent.appendChild(n);
  return n;
}
function tipEl() {
  if (!tip) { tip = document.createElement('div'); tip.className = 'chart-tip'; document.body.appendChild(tip); }
  return tip;
}
function bindTip(node, html) {
  node.addEventListener('mouseenter', () => { const t = tipEl(); t.innerHTML = html; t.classList.add('is-on'); });
  node.addEventListener('mousemove', e => {
    const t = tipEl();
    t.style.left = Math.min(e.clientX + 14, window.innerWidth - t.offsetWidth - 8) + 'px';
    t.style.top = (e.clientY + 14) + 'px';
  });
  node.addEventListener('mouseleave', () => tipEl().classList.remove('is-on'));
}
function niceTicks(min, max, count) {
  const span = max - min || 1;
  const step0 = span / Math.max(1, count);
  const mag = Math.pow(10, Math.floor(Math.log10(step0)));
  const err = step0 / mag;
  const step = (err >= 7.5 ? 10 : err >= 3.5 ? 5 : err >= 1.5 ? 2 : 1) * mag;
  const out = [];
  if (!isFinite(min) || !isFinite(max) || !(step > 0)) return out;
  // stop after 50 ticks, or if the step is too small to move v (huge values): otherwise this never ends
  for (let v = Math.ceil(min / step) * step; v <= max + 1e-9 && out.length < 50 && v + step !== v; v += step) out.push(+v.toFixed(10));
  return out;
}
function fmt(v, d) { return Number(v).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: d }); }
function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
function size(node, h) { const w = Math.max(280, node.clientWidth || 600); return { w, h: h || Math.round(Math.min(420, Math.max(260, w * 0.5))) }; }
function svgRoot(node, w, h, title) {
  node.innerHTML = '';
  return el('svg', { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: 'img', 'aria-label': title || 'chart' }, node);
}
/** Shrink a label's font until it fits maxW (browsers only; jsdom can't measure text). */
function fit(t, maxW, minPx = 9) {
  if (!t.getComputedTextLength || !(maxW > 0)) return t;
  const len = t.getComputedTextLength();
  if (len > maxW) {
    const px = parseFloat(getComputedStyle(t).fontSize) || 12;
    t.style.fontSize = Math.max(minPx, Math.floor(px * maxW / len * 10) / 10) + 'px';
  }
  return t;
}
function xTitle(s, M, w, h, label) {
  const t = el('text', { x: M.l + (w - M.l - M.r) / 2, y: h - 6, 'text-anchor': 'middle', class: 'axis-title', text: label }, s);
  if (!t.getComputedTextLength) return;
  if (t.getComputedTextLength() > w - M.l - M.r) t.setAttribute('x', w / 2);   // use the full width
  if (t.getComputedTextLength() > w - 8) {                                     // still too long: two lines
    const words = String(label ?? '').split(' '), mid = Math.ceil(words.length / 2);
    t.textContent = '';
    // second line keeps the usual baseline; the first sits one line above it (still below the tick labels)
    [words.slice(0, mid).join(' '), words.slice(mid).join(' ')].forEach((line, i) =>
      el('tspan', { x: t.getAttribute('x'), dy: i ? '1.15em' : '-1.15em', text: line }, t));
    return;
  }
  fit(t, w - 8);
}
function yTitle(s, M, h, label) {
  const t = el('text', { transform: `translate(12 ${M.t + (h - M.t - M.b) / 2}) rotate(-90)`, 'text-anchor': 'middle', class: 'axis-title', text: label }, s);
  if (t.getComputedTextLength && t.getComputedTextLength() > h - M.t - M.b) t.setAttribute('transform', `translate(12 ${h / 2}) rotate(-90)`);
  fit(t, h - 8);
}
const GRID = 'stroke:var(--chart-grid);stroke-width:1';
const AXIS = 'stroke:var(--chart-axis);stroke-width:1';

// ---------- line ----------
function line(node, o) {
  const { w, h } = size(node, o.height);
  const M = { t: 18, r: o.endLabels === false ? 16 : Math.min(150, w * 0.26), b: 48, l: 56 };
  const s = svgRoot(node, w, h, o.title);
  const xs = o.series.flatMap(se => se.points.map(p => +p[0]));
  const ys = o.series.flatMap(se => se.points.map(p => +p[1]));
  const x0 = Math.min(...xs), x1 = Math.max(...xs);
  let y0 = o.yMin, y1 = o.yMax;
  if (y0 === undefined || y1 === undefined) { const lo = Math.min(...ys), hi = Math.max(...ys), pad = (hi - lo) * 0.12 || 1; y0 = lo - pad; y1 = hi + pad; }
  const X = v => M.l + (v - x0) / (x1 - x0 || 1) * (w - M.l - M.r);
  const Y = v => h - M.b - (v - y0) / (y1 - y0 || 1) * (h - M.t - M.b);
  (o.bands || []).forEach(b => {
    el('rect', { x: X(b.from), y: M.t, width: Math.max(2, X(b.to) - X(b.from)), height: h - M.t - M.b, style: 'fill:var(--band-ink);opacity:0.06' }, s);
    el('text', { x: (X(b.from) + X(b.to)) / 2, y: M.t + 12, 'text-anchor': 'middle', class: 'axis-title', text: b.label }, s);
  });
  niceTicks(y0, y1, 5).forEach(t => {
    el('line', { x1: M.l, x2: w - M.r, y1: Y(t), y2: Y(t), style: GRID }, s);
    el('text', { x: M.l - 8, y: Y(t) + 4, 'text-anchor': 'end', text: fmt(t, o.yDecimals ?? 0) + (o.ySuffix || '') }, s);
  });
  const xt = o.xTicks || [...new Set(xs)].sort((a, b) => a - b);
  xt.forEach(t => el('text', { x: X(t), y: h - M.b + 18, 'text-anchor': 'middle', text: String(t) }, s));
  el('line', { x1: M.l, x2: w - M.r, y1: h - M.b, y2: h - M.b, style: AXIS }, s);
  const labels = [];
  [...o.series].sort((a, b) => (a.emphasis ? 1 : 0) - (b.emphasis ? 1 : 0)).forEach(se => {
    const d = se.points.map((p, i) => (i ? 'L' : 'M') + X(+p[0]).toFixed(1) + ' ' + Y(+p[1]).toFixed(1)).join(' ');
    const path = el('path', { d, fill: 'none', style: `stroke:${se.color};stroke-width:${se.emphasis ? 3 : 1.6};opacity:${se.emphasis ? 1 : 0.6};stroke-linejoin:round;stroke-linecap:round` }, s);
    if (!reduced() && !node.dataset.drawn && path.getTotalLength) {
      const len = path.getTotalLength();
      path.style.strokeDasharray = len; path.style.strokeDashoffset = len;
      path.getBoundingClientRect();
      path.style.transition = 'stroke-dashoffset 1300ms cubic-bezier(0.22,1,0.36,1)';
      requestAnimationFrame(() => requestAnimationFrame(() => { path.style.strokeDashoffset = 0; }));
    }
    se.points.forEach(p => {
      const c = el('circle', { cx: X(+p[0]), cy: Y(+p[1]), r: se.emphasis ? 4.5 : 3, style: `fill:${se.color};stroke:var(--band-bg);stroke-width:1.5` }, s);
      bindTip(c, `<b>${esc(se.name)}</b><br>${esc(o.xLabel)}: ${esc(p[0])}<br>${esc(o.yLabel)}: ${fmt(+p[1], 1)}${o.ySuffix || ''}`);
    });
    const last = se.points[se.points.length - 1];
    labels.push({ y: Y(+last[1]), x: X(+last[0]), name: se.label || se.name, color: se.color, emphasis: se.emphasis });
  });
  if (o.endLabels !== false) {
    labels.sort((a, b) => a.y - b.y);
    for (let i = 1; i < labels.length; i++) if (labels[i].y - labels[i - 1].y < 15) labels[i].y = labels[i - 1].y + 15;
    labels.forEach(l => fit(el('text', { x: l.x + 10, y: l.y + 4, style: `fill:${l.color};font-size:${l.emphasis ? 13 : 12}px;${l.emphasis ? 'font-weight:700' : ''}`, text: l.name }, s), w - l.x - 12, 8));
  }
  xTitle(s, M, w, h, o.xLabel); yTitle(s, M, h, o.yLabel);
  node.dataset.drawn = '1';
}

// ---------- dot + whisker (horizontal) ----------
function dots(node, o) {
  const rowH = 36;
  const w = Math.max(280, node.clientWidth || 600);
  const M = { t: 34, r: 24, b: 50, l: Math.min(210, w * 0.4) + 22 };
  const h = M.t + M.b + rowH * o.rows.length;
  const s = svgRoot(node, w, h, o.title);
  const lo = Math.min(0, ...o.rows.map(r => r.lo ?? r.value)), hi = Math.max(0, ...o.rows.map(r => r.hi ?? r.value));
  const pad = (hi - lo) * 0.08;
  const x0 = o.xMin ?? lo - pad, x1 = o.xMax ?? hi + pad;
  const X = v => M.l + (v - x0) / (x1 - x0) * (w - M.l - M.r);
  niceTicks(x0, x1, 6).forEach(t => {
    el('line', { x1: X(t), x2: X(t), y1: M.t, y2: h - M.b, style: GRID }, s);
    el('text', { x: X(t), y: h - M.b + 18, 'text-anchor': 'middle', text: (t > 0 ? '+' : '') + fmt(t, 1) }, s);
  });
  el('line', { x1: X(0), x2: X(0), y1: M.t, y2: h - M.b, style: 'stroke:var(--chart-axis);stroke-width:1.4' }, s);
  o.rows.forEach((r, i) => {
    const y = M.t + rowH * i + rowH / 2;
    fit(el('text', { x: M.l - 14, y: y + 4, 'text-anchor': 'end', style: r.muted ? '' : 'fill:var(--band-ink);font-size:13px', text: r.label }, s), M.l - 18);
    const col = r.color || (r.muted ? 'var(--c-mid)' : 'var(--c-strong)');
    if (r.lo !== undefined) el('line', { x1: X(r.lo), x2: X(r.hi), y1: y, y2: y, style: `stroke:${col};stroke-width:2.2;stroke-linecap:round` }, s);
    const c = el('circle', { cx: X(r.value), cy: y, r: 6, style: `fill:${r.hollow ? 'var(--band-bg)' : col};stroke:${col};stroke-width:2` }, s);
    bindTip(c, `<b>${esc(r.label)}</b><br>${r.value > 0 ? '+' : ''}${fmt(r.value, 2)} pts` + (r.lo !== undefined ? `<br>95% range: ${fmt(r.lo, 2)} to ${fmt(r.hi, 2)}` : '') + (r.note ? `<br>${esc(r.note)}` : ''));
  });
  xTitle(s, M, w, h, o.xLabel);
  // row-axis title sits at the top of the label column, like a column heading
  fit(el('text', { x: M.l - 14, y: 16, 'text-anchor': 'end', class: 'axis-title', text: o.yLabel }, s), M.l - 18);
  // which side of zero is which (only where there's room)
  if (X(0) - M.l > 130) el('text', { x: X(0) - 8, y: 16, 'text-anchor': 'end', class: 'axis-title', text: o.leftHint || '← less short sleep' }, s);
  if (w - M.r - X(0) > 130) el('text', { x: X(0) + 8, y: 16, 'text-anchor': 'start', class: 'axis-title', text: o.rightHint || 'more short sleep →' }, s);
}

// ---------- grouped vertical bars ----------
function bars(node, o) {
  const { w, h } = size(node, o.height);
  const M = { t: 20, r: 12, b: o.rotate ? 96 : 64, l: 56 };
  const s = svgRoot(node, w, h, o.title);
  const vals = o.series.flatMap(se => se.values);
  const y1 = o.yMax ?? Math.max(...vals) * 1.15, y0 = Math.min(0, ...vals);
  const Y = v => h - M.b - (v - y0) / (y1 - y0) * (h - M.t - M.b);
  niceTicks(y0, y1, 5).forEach(t => {
    el('line', { x1: M.l, x2: w - M.r, y1: Y(t), y2: Y(t), style: GRID }, s);
    el('text', { x: M.l - 8, y: Y(t) + 4, 'text-anchor': 'end', text: fmt(t, o.yDecimals ?? 1) + (o.ySuffix || '') }, s);
  });
  const gw = (w - M.l - M.r) / o.categories.length;
  const bw = Math.min(34, gw * 0.74 / o.series.length);
  o.categories.forEach((c, ci) => {
    const gx = M.l + gw * ci + (gw - bw * o.series.length) / 2;
    o.series.forEach((se, si) => {
      const v = se.values[ci];
      const x = gx + si * bw;
      const top = Math.min(Y(v), Y(0)), ht = Math.abs(Y(0) - Y(v));
      const r = el('rect', { x: x + 1, y: top, width: Math.max(1, bw - 2), height: ht, rx: 2, style: `fill:${se.color}` }, s);
      bindTip(r, `<b>${esc(c)}</b><br>${esc(se.name)}: ${fmt(v, o.valueDecimals ?? 1)}${o.ySuffix || ''}`);
      if (o.valueLabels) el('text', { x: x + bw / 2, y: (v >= 0 ? Y(v) - 5 : Y(v) + 13), 'text-anchor': 'middle', style: 'font-size:11px;fill:var(--band-ink)', text: fmt(v, o.valueDecimals ?? 1) }, s);
    });
    const cx = M.l + gw * ci + gw / 2;
    if (o.rotate) {
      el('text', { transform: `translate(${cx} ${h - M.b + 14}) rotate(-35)`, 'text-anchor': 'end', text: c }, s);
    } else {
      const maxc = Math.max(7, Math.floor(gw / 6.5));
      const words = String(c).split(' '); const lines = []; let cur = '';
      words.forEach(wd => { if ((cur + ' ' + wd).trim().length > maxc && cur) { lines.push(cur); cur = wd; } else cur = (cur + ' ' + wd).trim(); });
      lines.push(cur);
      lines.slice(0, 3).forEach((ln, li) => el('text', { x: cx, y: h - M.b + 18 + li * 14, 'text-anchor': 'middle', text: ln }, s));
    }
  });
  el('line', { x1: M.l, x2: w - M.r, y1: Y(0), y2: Y(0), style: AXIS }, s);
  xTitle(s, M, w, h, o.xLabel); yTitle(s, M, h, o.yLabel);
  if (o.legend !== false && o.series.length > 1) legend(node, o.series);
}

// ---------- scatter ----------
function scatter(node, o) {
  const { w, h } = size(node, o.height || 420);
  const M = { t: 18, r: 24, b: 50, l: 58 };
  const s = svgRoot(node, w, h, o.title);
  const xs = o.points.map(p => p.x), ys = o.points.map(p => p.y);
  const px = (Math.max(...xs) - Math.min(...xs)) * 0.06 || 1, py = (Math.max(...ys) - Math.min(...ys)) * 0.08 || 1;
  const x0 = Math.min(...xs) - px, x1 = Math.max(...xs) + px, y0 = Math.min(...ys) - py, y1 = Math.max(...ys) + py;
  const X = v => M.l + (v - x0) / (x1 - x0) * (w - M.l - M.r);
  const Y = v => h - M.b - (v - y0) / (y1 - y0) * (h - M.t - M.b);
  niceTicks(y0, y1, 5).forEach(t => {
    el('line', { x1: M.l, x2: w - M.r, y1: Y(t), y2: Y(t), style: GRID }, s);
    el('text', { x: M.l - 8, y: Y(t) + 4, 'text-anchor': 'end', text: (t > 0 && o.signed ? '+' : '') + fmt(t, 1) }, s);
  });
  niceTicks(x0, x1, 6).forEach(t => el('text', { x: X(t), y: h - M.b + 18, 'text-anchor': 'middle', text: fmt(t, 0) + (o.xSuffix || '') }, s));
  el('line', { x1: M.l, x2: w - M.r, y1: h - M.b, y2: h - M.b, style: AXIS }, s);
  if (y0 < 0 && y1 > 0) el('line', { x1: M.l, x2: w - M.r, y1: Y(0), y2: Y(0), style: 'stroke:var(--chart-axis);stroke-width:1.2' }, s);
  if (o.fit) {
    const n = xs.length, mx = xs.reduce((a, b) => a + b) / n, my = ys.reduce((a, b) => a + b) / n;
    let sxy = 0, sxx = 0; xs.forEach((x, i) => { sxy += (x - mx) * (ys[i] - my); sxx += (x - mx) ** 2; });
    const b = sxy / sxx, a = my - b * mx, xa = Math.min(...xs), xb = Math.max(...xs);
    el('line', { x1: X(xa), y1: Y(a + b * xa), x2: X(xb), y2: Y(a + b * xb), style: 'stroke:var(--band-ink);stroke-width:1.3;stroke-dasharray:5 5;opacity:0.55' }, s);
  }
  o.points.forEach(p => {
    const g = el('g', {}, s);
    el('circle', { cx: X(p.x), cy: Y(p.y), r: p.short ? 10 : 6, style: `fill:${p.color};opacity:0.92` }, g);
    if (p.short) el('text', { x: X(p.x), y: Y(p.y) + 3, 'text-anchor': 'middle', style: 'fill:#fff;font-size:8px;font-weight:700;pointer-events:none', text: p.short }, g);
    if (p.label) el('text', { x: X(p.x) + 13, y: Y(p.y) + 4, style: 'fill:var(--band-ink);font-size:12px', text: p.label }, s);
    bindTip(g, p.tip || esc(p.label || ''));
  });
  xTitle(s, M, w, h, o.xLabel); yTitle(s, M, h, o.yLabel);
  if (o.legendItems) legend(node, o.legendItems);
}

function legend(node, items) {
  const d = document.createElement('div');
  d.className = 'chart-legend';
  items.forEach(it => {
    const sp = document.createElement('span');
    const i = document.createElement('i'); i.style.background = it.color;
    sp.appendChild(i); sp.appendChild(document.createTextNode(it.name));
    d.appendChild(sp);
  });
  node.appendChild(d);
}

// ---------- generic spec (used by the chat page) ----------
const PALETTE = ['var(--c-strong)', 'var(--c-none)', 'var(--c-purple)', 'var(--c-red)', 'var(--c-mid)'];
function fromSpec(node, spec) {
  const series = (spec.series || []).slice(0, 5).map((se, i) => ({ name: String(se.name || ''), color: PALETTE[i], points: (se.points || []).filter(p => p && p.length >= 2 && isFinite(+p[1])), emphasis: true }));
  if (!series.length || !series.some(se => se.points.length)) { node.textContent = '(no data to chart)'; return; }
  if (spec.type === 'line') {
    return line(node, { series, xLabel: spec.x_label, yLabel: spec.y_label, endLabels: series.length > 1, title: spec.title, yDecimals: 1 });
  }
  if (spec.type === 'scatter') {
    const pts = series.flatMap(se => se.points.map(p => ({ x: +p[0], y: +p[1], color: se.color, label: p[2] ? String(p[2]) : '',
      tip: `${p[2] ? '<b>' + esc(p[2]) + '</b><br>' : ''}${esc(spec.x_label)}: ${esc(p[0])}<br>${esc(spec.y_label)}: ${esc(p[1])}` })));
    return scatter(node, { points: pts, xLabel: spec.x_label, yLabel: spec.y_label, legendItems: series.length > 1 ? series : null });
  }
  const cats = [...new Set(series.flatMap(se => se.points.map(p => String(p[0]))))];
  const bs = series.map(se => ({ name: se.name, color: se.color, values: cats.map(c => { const p = se.points.find(q => String(q[0]) === c); return p ? +p[1] : 0; }) }));
  return bars(node, { categories: cats, series: bs, xLabel: spec.x_label, yLabel: spec.y_label, rotate: cats.length > 7, valueLabels: cats.length * bs.length <= 14, title: spec.title });
}


export function hideTip() { if (tip) tip.classList.remove('is-on'); }

export const kinds = { line, dots, bars, scatter, fromSpec };

/** Draw chart `kind` into `node`. Safe to call again (redraws from scratch). */
export function draw(node, kind, opts) {
  const fn = kinds[kind];
  if (!fn) throw new Error(`unknown chart kind: ${kind}`);
  return fn(node, opts);
}
