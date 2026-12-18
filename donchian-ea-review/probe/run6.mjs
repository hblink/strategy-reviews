import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const bars = [
  { time: 1000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 2000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 3000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 4000, open: 100, high: 101, low: 94, close: 96, volume: 1 },
  { time: 5000, open: 96, high: 101, low: 96, close: 100, volume: 1 },
];
const r = await evaluatePine({ source: readFileSync('probe/probe-qty.pine','utf8'), bars, symbol: 'PROBE', timeframe: '1D', allowStrategy: true });
console.log('ok', r.ok, r.error ?? '');
console.log('trades', JSON.stringify(r.strategy?.trades ?? []));
console.log('open', JSON.stringify(r.strategy?.open ?? []));
console.log('syminfo.mintick?', r.notes ?? '', r.warnings ?? '');
