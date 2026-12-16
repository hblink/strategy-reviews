// Parity: our ALMA Pine vs TA-Lib's published reference output (alma.csv).
import { readFileSync, writeFileSync } from 'node:fs';
import { evaluatePine } from '/home/ubuntu/marketview-terminal/server/pine.mjs';

const csvPath = process.argv[2];
const lines = readFileSync(csvPath, 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const rows = lines.filter(l => !l.startsWith('#') && !l.startsWith('date'));
const bars = [];
const ref = [];
for (const r of rows) {
  const [date, o, h, l, c, v, out] = r.split(',');
  bars.push({
    time: Math.floor(Date.parse(date + 'T00:00:00Z') / 1000),
    open: +o, high: +h, low: +l, close: +c, volume: +v,
  });
  ref.push(out === '' ? null : +out);
}

const source = readFileSync('/home/ubuntu/reviews/alma/alma.pine', 'utf8');
const res = await evaluatePine({ source, bars, symbol: 'IBM', timeframe: '1D' });
if (!res.ok) { console.log('REFUSED:', res.error); process.exit(1); }
const plots = res.plots ?? res.series ?? [];
const alma = plots.find(p => (p.title ?? p.name ?? '').toUpperCase() === 'ALMA');
if (!alma) { console.log('plots:', plots.map(p => p.title ?? p.name)); process.exit(1); }
const byTime = new Map((alma.points ?? []).map(pt => [pt.time, pt.value]));
const vals = bars.map(b => byTime.has(b.time) ? byTime.get(b.time) : null);

let n = 0, worst = 0, worstIdx = -1, firstIdx = -1, missing = 0;
for (let i = 0; i < ref.length; i++) {
  const got = vals[i];
  if (ref[i] === null) {
    if (got !== null && got !== undefined && !Number.isNaN(got)) missing++;
    continue;
  }
  if (got === null || got === undefined) { missing++; continue; }
  const d = Math.abs(got - ref[i]);
  if (firstIdx < 0) firstIdx = i;
  n++;
  if (d > worst) { worst = d; worstIdx = i; }
}
const summary = {
  bars: bars.length, compared: n, first_ref_bar: firstIdx, worst_abs_diff: worst,
  worst_bar: worstIdx, worst_date: worstIdx >= 0 ? new Date(bars[worstIdx].time * 1000).toISOString().slice(0, 10) : null,
  warmup_violations: missing, tolerance: 1e-6, pass: worst < 1e-6 && missing === 0,
  sample: ref.map((r, i) => ({ date: new Date(bars[i].time * 1000).toISOString().slice(0, 10), ref: r, ours: vals[i] ?? null }))
    .filter(s => s.ref !== null).slice(-5),
};
writeFileSync('/home/ubuntu/reviews/alma/parity_talib.json', JSON.stringify(summary, null, 2));
console.log(JSON.stringify({ ...summary, sample: undefined }, null, 2));
console.log('last 5:', summary.sample.map(s => `${s.date} ref=${s.ref.toFixed(8)} ours=${Number(s.ours).toFixed(8)}`).join(' | '));
