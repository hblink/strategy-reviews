// Probe what history the terminal's own data path (server/market-data.mjs) can give.
import { fetchTerminalSeries } from '/home/papa/marketview-terminal/server/market-data.mjs';
const cands = [['GC=F','1h','2y'],['GC=F','1D','10y'],['NQ=F','1h','2y'],['NQ=F','1D','10y'],['SPY','1D','10y'],['BTC-USD','1h','2y'],['EURUSD=X','1h','2y']];
for (const [sym, tf, range] of cands) {
  try {
    const r = await fetchTerminalSeries(sym, tf, range);
    const b = r?.bars ?? [];
    console.log(sym, tf, range, b.length, b.length ? new Date(b[0].time*1000).toISOString().slice(0,10)+' -> '+new Date(b[b.length-1].time*1000).toISOString().slice(0,10) : '');
  } catch (e) { console.log(sym, tf, range, 'err', e.message.slice(0,90)); }
}
