// Run the algojan EMA+VWAP strategy over a settings grid on 5-minute bars.
import { readFileSync, writeFileSync } from 'node:fs';
import { evaluatePine } from '/home/ubuntu/marketview-terminal/server/pine.mjs';

const src = readFileSync('/home/ubuntu/reviews/algojan-emavwap/algojan-ema-vwap.pine', 'utf8');
const datasets = [
  { name: 'ES=F', path: '/tmp/es5m.json' },
  { name: 'SPY', path: '/tmp/spy5m.json' },
];
const grid = [];
for (const anchor of ['Day', 'Week', 'Month'])
  for (const entryMode of ['Cross', 'State'])
    for (const oneWinner of [true, false])
      for (const useAtrStop of [false, true])
        grid.push({ anchor, entryMode, oneWinner, useAtrStop });

const pick = (s) => ({
  trades: s.trades, netProfit: +s.netProfit.toFixed(2), winRate: +(s.winRate * 100).toFixed(1),
  profitFactor: s.profitFactor === null ? null : +s.profitFactor.toFixed(3),
  maxDrawdown: +s.maxDrawdown.toFixed(2), returnPct: +(s.returnPct * 100).toFixed(3),
  sharpe: s.sharpe === null ? null : +s.sharpe.toFixed(3), wins: s.wins, losses: s.losses,
});

const out = { generated: new Date().toISOString(), grid, results: {} };
for (const ds of datasets) {
  const bars = JSON.parse(readFileSync(ds.path, 'utf8'));
  out.results[ds.name] = { bars: bars.length, first: bars[0].time, last: bars.at(-1).time, runs: [] };
  for (const g of grid) {
    const res = await evaluatePine({
      source: src, bars, symbol: ds.name, timeframe: '5m', allowStrategy: true, inputs: g,
    });
    if (!res.ok) { out.results[ds.name].runs.push({ ...g, error: res.error }); continue; }
    out.results[ds.name].runs.push({ ...g, ...pick(res.strategy.stats), equitySource: res.strategy.equitySource });
    process.stderr.write('.');
  }
  process.stderr.write(` ${ds.name} done\n`);
}
writeFileSync('/home/ubuntu/reviews/algojan-emavwap/grid.json', JSON.stringify(out, null, 2));
console.log('wrote grid.json', Object.entries(out.results).map(([k, v]) => `${k}:${v.runs.length}`).join(' '));
