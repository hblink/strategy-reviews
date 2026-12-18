#!/usr/bin/env node
/**
 * Run the RepaintCheck port in both modes over every dataset and write the
 * record the article's numbers come from.
 *
 *   node run-record.mjs
 *
 * Every number in the write-up must be readable here; nothing is typed by hand.
 */
import { readFileSync, writeFileSync } from 'node:fs';

const REPO = process.env.MV_TERMINAL ?? '/home/ubuntu/marketview-terminal';
const { evaluatePine } = await import(`${REPO}/server/pine.mjs`);

const source = readFileSync('pine/repaint-check.pine', 'utf8');

const datasets = [
  { file: 'data/eurusd_1h.json', symbol: 'EURUSD', timeframe: '1H', label: 'EURUSD 1H (Yahoo via terminal)' },
  { file: 'data/spy_1d.json', symbol: 'SPY', timeframe: '1D', label: 'SPY 1D, ten years' },
  { file: 'data/btcusd_1h.json', symbol: 'BTCUSD', timeframe: '1H', label: 'BTCUSD 1H' },
];

const modes = ['Moving average (control)', 'ZigZag-style write-back'];

const load = (file) => {
  const raw = JSON.parse(readFileSync(file, 'utf8'));
  const list = Array.isArray(raw) ? raw : (raw.bars ?? []);
  return list.map((b) => ({ ...b, time: b.time > 1e11 ? Math.round(b.time / 1000) : b.time }));
};

const lastValue = (result, title) => {
  const p = result.plots.find((plot) => plot.title === title);
  return p && p.points.length ? p.points[p.points.length - 1].value : null;
};

const rows = [];
for (const ds of datasets) {
  const bars = load(ds.file);
  for (const mode of modes) {
    const result = await evaluatePine({
      source,
      bars,
      symbol: ds.symbol,
      timeframe: ds.timeframe,
      inputs: { mode, length: 12, window: 300 },
    });
    if (!result.ok) throw new Error(`${ds.symbol} ${mode}: ${result.error}`);
    if (result.inputWarnings?.length) throw new Error(`${ds.symbol} ${mode}: input warnings ${JSON.stringify(result.inputWarnings)}`);
    const checked = lastValue(result, 'bars_checked');
    const changed = lastValue(result, 'changed_bars');
    rows.push({
      dataset: ds.label,
      file: ds.file,
      symbol: ds.symbol,
      timeframe: ds.timeframe,
      bars: bars.length,
      firstBar: new Date(bars[0].time * 1000).toISOString().slice(0, 10),
      lastBar: new Date(bars[bars.length - 1].time * 1000).toISOString().slice(0, 10),
      spanDays: Math.round((bars[bars.length - 1].time - bars[0].time) / 86400),
      mode,
      closedBarsChecked: checked,
      changedAfterClose: changed,
      changedPct: checked ? +((100 * changed) / checked).toFixed(2) : null,
      pivotDepth: 12,
      window: 300,
      verdict: changed === 0 ? 'no value changed after its bar closed' : 'the series repaints',
    });
    console.log(`${ds.symbol} ${ds.timeframe} ${mode}: ${changed}/${checked} changed`);
  }
}

const record = {
  study: 'repaintcheck',
  source: {
    tool: 'RepaintCheck.mq5 by Allan Ninal',
    page: 'https://www.mql5.com/en/code/80718',
    download: 'https://www.mql5.com/en/code/download/80718/RepaintCheck.mq5',
    bytes: readFileSync('src/RepaintCheck.mq5').length,
  },
  port: {
    file: 'pine/repaint-check.pine',
    engine: 'MarketView Terminal Pine v6',
    semantics: {
      storedValue: 'the value a live read returns at the bar close',
      reReadWindow: 'last 300 stored closed bars, every later bar',
      tolerance: '1e-10 relative',
      pivotDelay: 'confirmation delay emulated explicitly: the engine marks a pivot at once, TradingView confirms it `length` bars later',
    },
  },
  // Figures the source tool's author reports on the tool page, quoted rather
  // than recomputed: they are not reproducible here, because this engine has no
  // tick stream and cannot host the original harness.
  quotedFromSource: {
    page: 'https://www.mql5.com/en/code/80718',
    instrument: 'EURUSD H1, July to October 2026, every tick',
    ticks: 2933976,
    closedBarsChecked: 1584,
    changedZigZag: 345,
    changedMovingAverage: 0,
    examplesKept: 20,
    defaultWindow: 300,
  },
  data: { source: 'MarketView Terminal market-data path (fetchTerminalSeries)', files: datasets.map((d) => d.file) },
  rows,
  generatedAt: new Date().toISOString(),
};
writeFileSync('record.json', JSON.stringify(record, null, 2) + '\n');

const header = '| dataset | timeframe | mode | closed bars checked | changed after the close | share | verdict |\n|---|---|---|---|---|---|---|\n';
const body = rows
  .map((r) => `| ${r.symbol} | ${r.timeframe} | ${r.mode} | ${r.closedBarsChecked} | ${r.changedAfterClose} | ${r.changedPct}% | ${r.verdict} |`)
  .join('\n');
writeFileSync('record-table.md', header + body + '\n');
console.log('wrote record.json and record-table.md');
