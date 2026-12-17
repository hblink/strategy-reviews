// Evaluate a Pine file in the marketview-terminal engine on synthetic bars.
// usage: node run_pine.mjs <file.pine> [bars]
import { readFileSync } from 'node:fs';
import { evaluatePine } from '/home/ubuntu/marketview-terminal/server/pine.mjs';

const file = process.argv[2];
const n = Number(process.argv[3] || 400);
const source = readFileSync(file, 'utf8');

let price = 100;
const bars = [];
const start = Date.UTC(2025, 0, 1);
for (let i = 0; i < n; i++) {
  const drift = Math.sin(i / 11) * 0.4 + 0.03;
  const open = price;
  const close = price + drift;
  const high = Math.max(open, close) + Math.abs(Math.sin(i)) * 0.3;
  const low = Math.min(open, close) - Math.abs(Math.cos(i)) * 0.3;
  bars.push({
    time: start + i * 86400000,
    open: Number(open.toFixed(4)),
    high: Number(high.toFixed(4)),
    low: Number(low.toFixed(4)),
    close: Number(close.toFixed(4)),
    volume: 1000 + i,
  });
  price = close;
}

const res = await evaluatePine({
  source, bars, symbol: 'TEST', timeframe: '1D', allowStrategy: true,
});
const out = {
  ok: res.ok,
  error: res.error ?? null,
  plots: res.plots ? Object.keys(res.plots).length : 0,
  trades: res.strategy?.trades?.length ?? res.strategy?.closedTrades?.length ?? null,
  strategyKeys: res.strategy ? Object.keys(res.strategy) : null,
};
console.log(JSON.stringify(out, null, 2));
