import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const bars = [
  { time: 1000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 2000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 3000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 4000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 5000, open: 100, high: 101, low: 94, close: 96, volume: 1 },
  { time: 6000, open: 96, high: 101, low: 96, close: 100, volume: 1 },
];
const r = await evaluatePine({ source: readFileSync('probe/probe-persist.pine','utf8'), bars, symbol: 'PROBE', timeframe: '1D', allowStrategy: true });
console.log('ok', r.ok, r.error ?? '');
console.log(JSON.stringify(r.strategy?.trades ?? []), 'open', JSON.stringify(r.strategy?.open ?? []));
for (const t of ['stop','eq','avg']) {
  const p = r.plots.find(x => x.title === t);
  console.log(t, p?.points?.map(q => [q.time, q.value]));
}
