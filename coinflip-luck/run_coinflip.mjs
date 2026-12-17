// Run CoinFlip.pine in the marketview-terminal Pine engine on real bars and dump the ledger.
// usage: node run_coinflip.mjs <file.pine> <bars.json> <seed> <hold> <out.json>
import { readFileSync, writeFileSync } from 'node:fs';
import { evaluatePine } from '/home/ubuntu/marketview-terminal/server/pine.mjs';

const [file, barsFile, seedArg, holdArg, outFile] = process.argv.slice(2);
const source = readFileSync(file, 'utf8');
const bars = JSON.parse(readFileSync(barsFile, 'utf8'));
const seed = Number(seedArg ?? 1);
const hold = Number(holdArg ?? 24);

const res = await evaluatePine({
  source,
  bars,
  symbol: 'XAUUSD',
  timeframe: '1H',
  allowStrategy: true,
  inputs: { seedIn: seed, holdIn: hold },
});

const trades = res.strategy?.trades ?? [];
const payload = {
  ok: res.ok,
  error: res.error ?? null,
  seed,
  hold,
  bars: bars.length,
  trades: trades.map((t) => ({
    direction: t.direction,
    entryBar: t.entryBar,
    exitBar: t.exitBar,
    entryPrice: t.entryPrice,
    exitPrice: t.exitPrice,
    profit: t.profit,
  })),
  stats: res.strategy?.stats ?? null,
};
if (outFile) writeFileSync(outFile, JSON.stringify(payload, null, 2) + '\n');
console.log(JSON.stringify({ ok: payload.ok, error: payload.error, trades: payload.trades.length }));
