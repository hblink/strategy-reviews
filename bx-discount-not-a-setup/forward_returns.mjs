import { pathToFileURL } from 'node:url';
import { readFileSync, writeFileSync } from 'node:fs';
const here = (name) => new URL(name, import.meta.url);
const { fetchBarsFor } = await import(pathToFileURL((process.env.MVT_REPO ?? '/home/ubuntu/marketview-terminal') + '/server/market-data.mjs').href);
const { signals, skips } = JSON.parse(readFileSync(here('signals.json'), 'utf8'));
const bars = (await fetchBarsFor('SPY', '1W')).bars;
const idx = new Map(bars.map((b, i) => [b.time, i]));
const ret = (i, n) => (i + n < bars.length ? (bars[i + n].close / bars[i].close - 1) * 100 : null);
const rows = signals.map((s) => {
  const i = idx.get(s.time);
  return { date: s.date, close: +s.close.toFixed(2), r13: ret(i, 13), r26: ret(i, 26) };
});
const med = (a) => { const v = a.filter((x) => x != null).sort((x, y) => x - y); return v.length ? v[Math.floor((v.length - 1) / 2)] : null; };
const r13 = rows.map((r) => r.r13), r26 = rows.map((r) => r.r26);
const out = {
  window: { first: bars[0] && new Date(bars[0].time * 1000).toISOString().slice(0, 10), last: new Date(bars.at(-1).time * 1000).toISOString().slice(0, 10), bars: bars.length },
  signals: rows.length, skips: skips.length,
  win13: r13.filter((x) => x != null && x > 0).length, win26: r26.filter((x) => x != null && x > 0).length,
  median13: med(r13), median26: med(r26),
  worst26: r26.filter((x) => x != null).length ? Math.min(...r26.filter((x) => x != null)) : null,
  best26: r26.filter((x) => x != null).length ? Math.max(...r26.filter((x) => x != null)) : null,
  rows,
};
writeFileSync(here('stats.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify({ ...out, rows: undefined }, null, 1));
console.table(rows.map((r) => ({ ...r, r13: r.r13?.toFixed(1), r26: r.r26?.toFixed(1) })));
