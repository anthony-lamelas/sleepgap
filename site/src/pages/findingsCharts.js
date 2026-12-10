/* Chart options for the Findings page, built once from the chart data. */
import D from '../data/charts.json';

const years = [2013, 2014, 2016, 2018, 2020, 2022];
const toPts = o => years.map(y => [y, o[y]]);
export const LEAN = { Blue: 'var(--c-blue)', Purple: 'var(--c-purple)', Red: 'var(--c-red)' };
const ci = r => ({ lo: +(r.coef - 1.96 * r.se).toFixed(2), hi: +(r.coef + 1.96 * r.se).toFixed(2) });
const sub = k => D.subgroups.find(x => x.group === k);
const PER_PROTECTION = 'Change in short sleep per added protection (percentage points)';

// 01 gap
export const gap = {
  title: 'Short sleep among wage workers by state group',
  xLabel: 'Survey year', yLabel: 'Wage workers sleeping < 7 h (%)', ySuffix: '%',
  yMin: 31, yMax: 39, xTicks: years,
  bands: [{ from: 2019.6, to: 2020.4, label: 'COVID' }],
  series: [
    { name: '1 protection', label: '1 protection', color: 'var(--c-mid)', points: toPts(D.workers_adj['1']) },
    { name: '2 protections', label: '2 protections', color: 'var(--c-mid)', points: toPts(D.workers_adj['2']) },
    { name: 'No protections', label: 'None', color: 'var(--c-none)', points: toPts(D.workers_adj.none), emphasis: true },
    { name: '3–4 protections', label: '3–4 protections', color: 'var(--c-strong)', points: toPts(D.workers_adj.strong), emphasis: true },
  ],
};

// 02 each protection
const order = ['Wage employees', 'Low-income wage employees', 'All adults', 'Retirees (check group)'];
export const each = {
  xLabel: PER_PROTECTION, yLabel: 'Group of adults',
  rows: order.map(g => D.twfe.find(r => r.group === g)).map(r => {
    const retirees = r.group.startsWith('Retirees');
    return { label: r.group, value: r.coef, ...ci(r), muted: retirees, hollow: retirees, note: retirees ? 'could be chance' : 'unlikely to be chance' };
  }),
};

// 03 who
const pick = [['all wage employees', 'All wage workers'], ['uninsured', 'Uninsured'], ['Hispanic', 'Hispanic'], ['men', 'Men'],
  ['low income (<$35k)', 'Income under $35k'], ['no college degree', 'No college degree'], ['renters', 'Renters'],
  ['White', 'White'], ['women', 'Women'], ['college grad', 'College grads'], ['Black', 'Black']];
export const who = {
  xLabel: PER_PROTECTION, yLabel: 'Wage workers who are…',
  rows: pick.map(([k, label]) => {
    const r = sub(k);
    return { label, value: r.coef, ...ci(r), color: k === 'Black' ? 'var(--c-none)' : (k === 'all wage employees' ? 'var(--band-ink)' : undefined), note: `${r.N.toLocaleString()} survey answers` };
  }),
};

// 04 exception
const ex = [['all wage employees', 'All wage workers'], ['White', 'White'], ['Hispanic', 'Hispanic'], ['Black', 'Black']];
export const exception = {
  xLabel: 'Wage workers, by race', yLabel: 'Rise in short sleep (percentage points)', valueLabels: true, yMax: 5,
  categories: ex.map(e => e[1]),
  series: [
    { name: 'No protections', color: 'var(--c-none)', values: ex.map(([k]) => sub(k).chg_none) },
    { name: '3–4 protections', color: 'var(--c-strong)', values: ex.map(([k]) => sub(k).chg_strong) },
  ],
};

// 06 politics
const pts = D.scatter.map(p => ({
  x: p.rep, y: p.change, short: p.state, color: LEAN[D.lean[p.state]] || 'var(--c-mid)',
  tip: `<b>${p.state}</b> · ${D.lean[p.state]}<br>Republican share 2020: ${p.rep}%<br>Change in worker short sleep: ${p.change > 0 ? '+' : ''}${p.change} pts<br>Protections in 2022: ${p.labor22} of 4`,
}));
export function correlation(xs, ys) {
  const n = xs.length, mx = xs.reduce((a, b) => a + b) / n, my = ys.reduce((a, b) => a + b) / n;
  let sxy = 0, sxx = 0, syy = 0;
  xs.forEach((x, i) => { sxy += (x - mx) * (ys[i] - my); sxx += (x - mx) ** 2; syy += (ys[i] - my) ** 2; });
  return sxy / Math.sqrt(sxx * syy);
}
export const politicsR = correlation(pts.map(p => p.x), pts.map(p => p.y));
export const politics = {
  points: pts, fit: true, signed: true, xSuffix: '%', height: 440,
  xLabel: 'Republican share of the 2020 presidential vote (%)', yLabel: 'Change in worker short sleep, 2013–14 to 2018–22 (pts)',
  legendItems: [{ name: 'Blue', color: LEAN.Blue }, { name: 'Purple', color: LEAN.Purple }, { name: 'Red', color: LEAN.Red }],
};

// 07 statehouses
const cats = ['Work hours & fatigue', 'Daylight saving / clock time', 'Infant safe sleep', 'Sleep health & disorders', 'School start times', 'Sleeping in public / camping'];
const short = { 'Work hours & fatigue': 'Work hours', 'Daylight saving / clock time': 'Daylight saving', 'Infant safe sleep': 'Infant safe sleep',
  'Sleep health & disorders': 'Sleep health', 'School start times': 'School start times', 'Sleeping in public / camping': 'Sleeping in public' };
const LEANS = ['Blue', 'Purple', 'Red'];
export const per10k = {
  xLabel: 'Type of sleep bill', yLabel: 'Bills per 10,000 introduced', valueLabels: true,
  categories: cats.map(c => short[c]),
  series: LEANS.map(l => ({ name: l + ' states', color: LEAN[l], values: cats.map(c => D.per10k[c][l]) })),
};
export const workdir = {
  xLabel: 'What the law does', yLabel: 'Laws enacted, 2011–2023', valueLabels: true, valueDecimals: 0, yDecimals: 0, height: 300,
  categories: ['Protect workers', 'Loosen limits'],
  series: LEANS.map(l => ({ name: l, color: LEAN[l], values: [D.work_dir.protects[l], D.work_dir.loosens[l]] })),
};
const dy = Object.keys(D.dst_by_year).map(Number).sort();
export const dst = {
  xLabel: 'Year', yLabel: 'Bills introduced', rotate: true, yDecimals: 0, valueDecimals: 0, height: 300,
  categories: dy.map(String), series: [{ name: 'Daylight saving bills', color: 'var(--c-purple)', values: dy.map(y => D.dst_by_year[y]) }],
};
export const billExamples = ['CO HB1401', 'NY S06578', 'OR SB1513', 'WI SB669', 'AL HB298']
  .map(key => { const [st, num] = key.split(' '); return D.examples.find(e => e.state === st && e.bill_number === num); })
  .filter(Boolean)
  .map(b => ({ ...b, shortTitle: b.title.length > 120 ? b.title.slice(0, 117) + '…' : b.title }));

// 08 topics
const tsel = ['Taxes & budget', 'Health', 'Families & social services', 'Housing & property', 'Labor & employment'];
export const topics = {
  xLabel: 'Bill topic', yLabel: 'Share of enacted bills (%)', ySuffix: '%', valueLabels: true,
  categories: tsel, series: LEANS.map(l => ({ name: l + ' states', color: LEAN[l], values: tsel.map(t => D.topics.find(x => x.topic === t)[l]) })),
};
