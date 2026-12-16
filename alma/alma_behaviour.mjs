import { readFileSync, writeFileSync } from 'node:fs';
import { evaluatePine } from '/home/ubuntu/marketview-terminal/server/pine.mjs';

const src = readFileSync('/home/ubuntu/reviews/alma/alma.pine', 'utf8');
const plotOf = (res, name) => {
  const p = (res.plots ?? []).find(q => (q.title ?? '').toUpperCase() === name);
  return p?.points ?? [];
};
const run = async (bars, symbol, inputs = {}) => {
  const r = await evaluatePine({ source: src, bars, symbol, timeframe: '1D', inputs });
  if (!r.ok) throw new Error(r.error);
  return r;
};

// ---- 1. step response: 60 bars at 100, then 200. How many bars until the line reaches 150?
const N = 120, stepAt = 60;
const bars = Array.from({ length: N }, (_, i) => {
  const c = i < stepAt ? 100 : 200;
  return { time: 946684800 + i * 86400, open: c, high: c, low: c, close: c, volume: 1e6 };
});
const stepRes = await run(bars, 'STEP', { showSMA: true });
const stepOut = {};
for (const name of ['ALMA', 'SMA']) {
  const pts = plotOf(stepRes, name);
  const hit = pts.find(p => p.value >= 150);
  stepOut[name] = hit ? { bars_after_step: Math.round((hit.time - (946684800 + stepAt * 86400)) / 86400), value: hit.value } : null;
}
// weight kernel, reported so the lag number is explainable
const kernel = (() => {
  const n = 9, m = Math.floor(0.85 * (n - 1)), s = n / 6;
  const w = Array.from({ length: n }, (_, j) => Math.exp(-((j - m) ** 2) / (2 * s * s)));
  const sum = w.reduce((a, b) => a + b, 0);
  return { peak_bar_index_from_oldest: m, bars_back_from_now: n - 1 - m, weights: w.map(x => +(x / sum).toFixed(6)) };
})();

// ---- 2. noise on real bars: std of first differences, ALMA vs SMA, same window
const raw = JSON.parse(readFileSync('/tmp/AAPL.json', 'utf8'));
const list = Array.isArray(raw) ? raw : (raw.bars ?? []);
const realBars = list.map(b => ({ ...b, time: b.time > 1e11 ? Math.round(b.time / 1000) : b.time }));
const realRes = await run(realBars, 'AAPL', { showSMA: true });
const diffs = name => {
  const v = plotOf(realRes, name).map(p => p.value);
  const d = v.slice(1).map((x, i) => x - v[i]);
  const mean = d.reduce((a, b) => a + b, 0) / d.length;
  return { n: d.length, std: Math.sqrt(d.reduce((a, b) => a + (b - mean) ** 2, 0) / d.length) };
};
const a = diffs('ALMA'), s = diffs('SMA');
const out = {
  step_test: { description: 'close steps 100 -> 200 at bar 60; bars until the line reaches 150', ...stepOut },
  kernel,
  noise_aapl: { window: 9, alma_std: +a.std.toFixed(4), sma_std: +s.std.toFixed(4), ratio: +(a.std / s.std).toFixed(3), bars_compared: a.n },
};
writeFileSync('/home/ubuntu/reviews/alma/behaviour.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
