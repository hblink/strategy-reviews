import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const { fetchTerminalSeries } = await import('/home/papa/marketview-terminal/server/market-data.mjs');
const src = readFileSync('probe/probe-mintick.pine','utf8');
for (const [sym, tf, rng] of [['GC=F','1h','1mo'],['EURUSD=X','1h','1mo'],['BTC-USD','1h','1mo'],['SPY','1D','1y'],['NQ=F','1D','1y']]) {
  const s = await fetchTerminalSeries(sym, tf, rng);
  const bars = (s?.bars ?? []).map(b=>({...b, time: b.time>1e11?Math.round(b.time/1000):b.time}));
  const r = await evaluatePine({ source: src, bars, symbol: sym, timeframe: tf });
  const mt = r.plots.find(p=>p.title==='mt'); const pc = r.plots.find(p=>p.title==='prec'); const c = r.plots.find(p=>p.title==='c');
  console.log(sym, tf, 'bars', bars.length, 'mintick', mt?.points?.[0]?.value, 'prec', pc?.points?.[0]?.value, 'close', c?.points?.[c.points.length-1]?.value);
}
