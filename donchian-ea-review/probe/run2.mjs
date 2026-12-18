import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const bars = [
  { time: 1000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 2000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 3000, open: 100, high: 101, low: 99, close: 100, volume: 1 },
  { time: 4000, open: 100, high: 101, low: 94, close: 96, volume: 1 },  // fill bar, low 94 < 95
  { time: 5000, open: 96, high: 101, low: 96, close: 100, volume: 1 },
];
let r = await evaluatePine({ source: readFileSync('probe/probe-entrybar.pine','utf8'), bars, symbol: 'PROBE', timeframe: '1D', allowStrategy: true });
console.log('entrybar probe ok', r.ok, r.error ?? '');
console.log(JSON.stringify(r.strategy?.trades ?? []), 'open', JSON.stringify(r.strategy?.open ?? []));

// Probe: can an exit stop be moved UP and then DOWN again (ratchet or free)?
const src3 = `//@version=6
strategy("probe move", overlay = true, initial_capital = 10000, margin_long = 1, margin_short = 1)
if bar_index == 1
    strategy.entry("L", strategy.long, qty = 1)
var float lvl = na
if bar_index == 2
    lvl := 99
if bar_index == 3
    lvl := 90
if strategy.position_size > 0
    strategy.exit("XL", "L", stop = lvl)
plot(lvl, "stop")
`;
r = await evaluatePine({ source: src3, bars, symbol: 'PROBE', timeframe: '1D', allowStrategy: true });
console.log('move probe ok', r.ok, r.error ?? '');
console.log(JSON.stringify(r.strategy?.trades ?? []), 'open', JSON.stringify(r.strategy?.open ?? []));
