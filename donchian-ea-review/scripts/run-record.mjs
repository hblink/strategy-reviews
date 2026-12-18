#!/usr/bin/env node
/**
 * Donchian Channel Breakout EA — run the Pine port through the terminal's native broker.
 *
 *   node scripts/run-record.mjs [--smoke]
 *
 * Data comes from the terminal's own data path (server/market-data.mjs) and the
 * engine is the terminal's evaluatePine with allowStrategy. Every number in
 * record.json is read off result.strategy — nothing typed by hand.
 */
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const TERMINAL = process.env.MV_TERMINAL ?? '/home/papa/marketview-terminal';
const { evaluatePine } = await import(`${TERMINAL}/server/pine.mjs`);
const { fetchTerminalSeries } = await import(`${TERMINAL}/server/market-data.mjs`);

const source = readFileSync(join(ROOT, 'pine/channel-breakout.pine'), 'utf8');
const smoke = process.argv.includes('--smoke');

const MODES = [
  ['as-written', 'As written (live ATR)'],
  ['as-described', 'As described (initial stop distance)'],
];

const DATASETS = [
  { key: 'GC=F_1h', symbol: 'GC=F', timeframe: '1h', range: '2y', label: 'Gold futures GC=F 1H' },
  { key: 'GC=F_1D', symbol: 'GC=F', timeframe: '1D', range: '10y', label: 'Gold futures GC=F 1D, ten years' },
  { key: 'NQ=F_1h', symbol: 'NQ=F', timeframe: '1h', range: '2y', label: 'Nasdaq futures NQ=F 1H' },
  { key: 'SPY_1D', symbol: 'SPY', timeframe: '1D', range: '10y', label: 'SPY 1D, ten years' },
  { key: 'BTC-USD_1h', symbol: 'BTC-USD', timeframe: '1h', range: '2y', label: 'BTC-USD 1H' },
  { key: 'EURUSD=X_1h', symbol: 'EURUSD=X', timeframe: '1h', range: '2y', label: 'EURUSD 1H' },
];

const fmtDate = (t) => new Date(t * 1000).toISOString().slice(0, 10);

async function getBars(ds) {
  const r = await fetchTerminalSeries(ds.symbol, ds.timeframe, ds.range);
  const bars = (r?.bars ?? []).map((b) => ({ ...b, time: b.time > 1e11 ? Math.round(b.time / 1000) : b.time }));
  return bars;
}

function run(sourceText, bars, ds, modeLabel) {
  return evaluatePine({
    source: sourceText,
    bars,
    symbol: ds.symbol,
    timeframe: ds.timeframe,
    allowStrategy: true,
    inputs: { InpMode: modeLabel },
  });
}

function summarise(res, bars) {
  const s = res.strategy ?? {};
  const st = s.stats ?? {};
  const trades = s.trades ?? [];
  const open = s.open ?? [];
  // trade-level diagnostics from the ledger itself
  const exits = trades.map((t) => t.exitPrice);
  const dir = trades.map((t) => t.direction);
  const longs = dir.filter((d) => d === 'long').length;
  const shorts = dir.length - longs;
  let beCount = 0;
  for (const t of trades) {
    const near = Math.abs(t.exitPrice - t.entryPrice) <= Math.max(1e-9, Math.abs(t.entryPrice) * 1e-6);
    if (near) beCount += 1;
  }
  const wins = trades.filter((t) => (t.profit ?? 0) > 0).length;
  const grossWin = trades.filter((t) => (t.profit ?? 0) > 0).reduce((a, t) => a + t.profit, 0);
  const grossLoss = trades.filter((t) => (t.profit ?? 0) < 0).reduce((a, t) => a + t.profit, 0);
  return {
    ok: res.ok,
    error: res.error ?? null,
    bars: bars.length,
    firstBar: bars.length ? fmtDate(bars[0].time) : null,
    lastBar: bars.length ? fmtDate(bars[bars.length - 1].time) : null,
    trades: trades.length,
    openAtEnd: open.length,
    longs,
    shorts,
    wins,
    winRatePct: trades.length ? +(100 * wins / trades.length).toFixed(2) : null,
    pfRecomputed: grossLoss !== 0 ? +(grossWin / -grossLoss).toFixed(3) : null,
    exitAtEntryPrice: beCount,
    stats: st,
  };
}

const out = { generatedAt: new Date().toISOString(), port: 'pine/channel-breakout.pine', runs: [] };

if (smoke) {
  const ds = DATASETS[0];
  const bars = await getBars(ds);
  console.log('bars', bars.length, fmtDate(bars[0].time), fmtDate(bars[bars.length - 1].time));
  const t0 = Date.now();
  const res = await run(source, bars, ds, MODES[0][1]);
  console.log('ok', res.ok, res.error ?? '', 'ms', Date.now() - t0);
  if (res.ok) {
    console.log('strategy keys', Object.keys(res.strategy ?? {}));
    console.log('stats', JSON.stringify(res.strategy?.stats ?? {}));
    console.log('trades', (res.strategy?.trades ?? []).length, 'open', (res.strategy?.open ?? []).length);
    console.log('first trade', JSON.stringify((res.strategy?.trades ?? [])[0] ?? null));
    console.log('last trade', JSON.stringify((res.strategy?.trades ?? []).slice(-1)[0] ?? null));
  }
  process.exit(0);
}

mkdirSync(join(ROOT, 'data'), { recursive: true });
for (const ds of DATASETS) {
  const bars = await getBars(ds);
  for (const [key, label] of MODES) {
    const res = await run(source, bars, ds, label);
    if (!res.ok) {
      console.error('FAILED', ds.key, key, res.error);
      out.runs.push({ dataset: ds.key, mode: key, ok: false, error: res.error });
      continue;
    }
    const rec = { dataset: ds.key, label: ds.label, symbol: ds.symbol, timeframe: ds.timeframe, mode: key, ...summarise(res, bars) };
    out.runs.push(rec);
    console.log(ds.key, key, 'trades', rec.trades, 'pf', rec.pfRecomputed, 'win%', rec.winRatePct, 'be', rec.exitAtEntryPrice);
    const slug = ds.key.replace(/[^A-Za-z0-9]/g, '_');
    if (key === 'as-written') writeFileSync(join(ROOT, 'data', `${slug}.json`), JSON.stringify({ dataset: ds.key, bars }));
    writeFileSync(join(ROOT, 'data', `${slug}_ledger_${key}.json`), JSON.stringify({
      dataset: ds.key, mode: key, stats: res.strategy?.stats, trades: res.strategy?.trades, open: res.strategy?.open,
    }));
  }
}
writeFileSync(join(ROOT, 'record-raw.json'), JSON.stringify(out, null, 2) + '\n');
console.log('wrote record-raw.json');
