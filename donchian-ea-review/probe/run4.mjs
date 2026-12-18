import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
// bars: signal on bar 2 (t=3000); fill at bar 3 open = 100; bar 3 low = 94 (below stop 95) -> hit in fill bar?
const bars = [
  { time: 1000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 2000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 3000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 4000, open: 100, high: 101, low: 94, close: 96, volume: 1 },
  { time: 5000, open: 96, high: 101, low: 96, close: 100, volume: 1 },
];
const r = await evaluatePine({ source: readFileSync('probe/probe-fillbar.pine','utf8'), bars, symbol: 'PROBE', timeframe: '1D', allowStrategy: true });
console.log('ok', r.ok, r.error ?? '');
console.log('trades', JSON.stringify(r.strategy?.trades ?? []));
console.log('open', JSON.stringify(r.strategy?.open ?? []));
