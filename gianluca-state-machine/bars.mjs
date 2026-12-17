import { writeFileSync } from 'node:fs';
import { fetchBacktestBars } from '/home/ubuntu/marketview-terminal/server/market-data.mjs';
const [symbol, timeframe, range, out] = process.argv.slice(2);
const s = await fetchBacktestBars(symbol, timeframe, { range });
writeFileSync(out, JSON.stringify(s.bars.map(b => ({ time: b.time, open: b.open, high: b.high, low: b.low, close: b.close, volume: b.volume ?? 0 }))));
console.log(symbol, timeframe, s.bars.length, 'bars', new Date(s.bars[0].time).toISOString(), '->', new Date(s.bars.at(-1).time).toISOString(), 'source', s.source);
