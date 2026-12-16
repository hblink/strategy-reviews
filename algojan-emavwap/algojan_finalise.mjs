import { readFileSync, writeFileSync } from 'node:fs';
import { evaluatePine, renderPinePng } from '/home/ubuntu/marketview-terminal/server/pine.mjs';
const mine = readFileSync('/home/ubuntu/reviews/algojan-emavwap/algojan-ema-vwap.pine','utf8');
const ref = readFileSync('/home/ubuntu/reviews/algojan-emavwap/tvref/source.pine','utf8');
const out = { generated: new Date().toISOString(), runs: {} };
const econ = { 'ES=F': { mult: 5, cost: 5 }, 'SPY': { mult: 1, cost: 0.02 } };
for (const [sym, path] of [['ES=F','/tmp/es5m.json'],['SPY','/tmp/spy5m.json']]) {
  const bars = JSON.parse(readFileSync(path,'utf8'));
  const res = await evaluatePine({ source: mine, bars, symbol: sym, timeframe:'5m', allowStrategy:true });
  const s = res.strategy.stats, e = econ[sym];
  const netUsd = s.netProfit * e.mult - s.trades * e.cost;
  out.runs[sym] = {
    bars: bars.length, first: bars[0].time, last: bars.at(-1).time,
    settings: { anchor:'Day', entryMode:'Cross', oneWinner:true, useAtrStop:false },
    grossPoints: +s.netProfit.toFixed(2), netUsd: +netUsd.toFixed(2), costPerTrade: e.cost, multiplier: e.mult,
    trades: s.trades, wins: s.wins, losses: s.losses, winRatePct: +(s.winRate*100).toFixed(1),
    profitFactor: s.profitFactor === null ? null : +s.profitFactor.toFixed(3),
    maxDrawdownUsd: +(s.maxDrawdown*e.mult).toFixed(2), buyHoldPnlUsd: +(s.buyAndHoldPnl*e.mult).toFixed(2),
    tradesPerWeek: +(s.trades / ((bars.at(-1).time - bars[0].time)/604800)).toFixed(1),
  };
  const r = await evaluatePine({ source: ref, bars, symbol: sym, timeframe:'5m', allowStrategy:true });
  if (r.ok) {
    const rs = r.strategy.stats;
    out.runs[sym].reference = { trades: rs.trades, winRatePct: +(rs.winRate*100).toFixed(1),
      profitFactor: rs.profitFactor===null?null:+rs.profitFactor.toFixed(3),
      note: 'declares default_qty_type=percent_of_equity, 100% - its P&L is not comparable, only count and hit rate are' };
  }
  if (sym === 'ES=F') {
    const png = await renderPinePng(res, bars, { symbol: 'ES=F', timeframe: '5m' });
    writeFileSync('/home/ubuntu/reviews/algojan-emavwap/es-5m.png', Buffer.isBuffer(png) ? png : png.png);
  }
  process.stderr.write(`${sym} done\n`);
}
writeFileSync('/home/ubuntu/reviews/algojan-emavwap/summary.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify(out.runs, null, 2));
