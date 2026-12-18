import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
// bars: open 100, then bar 4 low dips to 94 (avg 100, initial stop 80, moved to 95 on bar 3)
const bars = [
  { time: 1000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 2000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 3000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 4000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 5000, open: 100, high: 101, low: 94, close: 96, volume: 1 },
  { time: 6000, open: 96, high: 101, low: 94, close: 100, volume: 1 },
  { time: 7000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
];
const r = await evaluatePine({ source: readFileSync('probe/probe-stop.pine','utf8'), bars, symbol: 'PROBE', timeframe: '1D', allowStrategy: true });
console.log('ok', r.ok, r.error ?? '');
console.log(JSON.stringify(r.strategy?.trades, null, 1));
console.log('open', JSON.stringify(r.strategy?.open));
const lvl = r.plots.find(p=>p.title==='stop');
console.log('stop levels', lvl?.points.map(p=>[p.time,p.value]));
