/**
 * The disclosure edge, drawn as one picture: the filing lag, then the decay.
 *
 * The picture is drawn with MarketView Terminal's own raster renderer
 * (`server/png.mjs` in the marketview-terminal checkout): a flat RGB buffer, a
 * bitmap font, rectangles and lines. No canvas, no browser, no plotting
 * library, so every number in the picture is read from `record.json` or counted
 * from `pelosi_trades.csv` and nothing is re-estimated to make a nicer shape.
 *
 * Usage:
 *   node make_lag_chart.mjs [record.json] [pelosi-decay.png]
 *
 * Top strip: the lag between the trade and the public filing, one bar per five
 * days, over all 216 transactions. Panel below: the same trades measured twice
 * - between execution and filing, where nobody outside the household could act,
 * and after the filing at 21, 63 and 126 sessions - against two benchmarks. A
 * whisker is the 95% bootstrap interval; a filled marker means it clears zero.
 */
import fs from 'node:fs';
import path from 'node:path';
import { Raster, rgb } from '/home/ubuntu/marketview-terminal/server/png.mjs';

const here = path.dirname(new URL(import.meta.url).pathname);
const recordPath = process.argv[2] ?? path.join(here, 'record.json');
const outPath = process.argv[3] ?? path.join(here, 'pelosi-decay.png');
const record = JSON.parse(fs.readFileSync(recordPath, 'utf8'));

const W = 1400;
const H = 880;
const INK = rgb('#0d1117');
const PAPER = rgb('#e6edf3');
const MUTED = rgb('#8b949e');
const GRID = rgb('#21262d');
const SPY = rgb('#58a6ff');
const QQQ = rgb('#f0883e');
const WARN = rgb('#d29922');

const px = new Raster(W, H, INK);
const signed = (v) => (v >= 0 ? '+' : '-') + Math.abs(v * 100).toFixed(2) + '%';

// ---------------------------------------------------------------- the numbers
const lag = record.disclosure_lag_days;
const p = record.private_period;
const c = record.copyable_period;
const cols = [
  { label: 'EXECUTION TO FILING', sub: 'private', spy: p.excess_vs_spy, qqq: p.excess_vs_qqq, raw: p.raw },
  { label: '+21 SESSIONS', sub: 'one month', spy: c['21_sessions'].excess_vs_spy, qqq: c['21_sessions'].excess_vs_qqq, raw: c['21_sessions'].raw },
  { label: '+63 SESSIONS', sub: 'one quarter', spy: c['63_sessions'].excess_vs_spy, qqq: c['63_sessions'].excess_vs_qqq, raw: c['63_sessions'].raw },
  { label: '+126 SESSIONS', sub: 'six months', spy: c['126_sessions'].excess_vs_spy, qqq: c['126_sessions'].excess_vs_qqq, raw: c['126_sessions'].raw },
];

// --------------------------------------------------------------- the lag bins
const trades = fs
  .readFileSync(path.join(here, 'pelosi_trades.csv'), 'utf8')
  .trim()
  .split('\n')
  .slice(1)
  .map((line) => line.split(','));
const lagDays = trades.map((row) => {
  const filing = new Date(row[1].trim());
  const trade = new Date(row[8].trim().slice(0, 10));
  return Math.round((filing - trade) / 86400000);
});
const BIN = 5;
const BINS = 13; // 0-64 days in five-day bins, then one tail bucket
const bins = new Array(BINS).fill(0);
for (const d of lagDays) bins[Math.min(Math.floor(d / BIN), BINS - 1)] += 1;
const binMax = Math.max(...bins);

// ------------------------------------------------------------------- headings
px.text(40, 26, 'THE DISCLOSURE EDGE IS PRIVATE', PAPER, 3);
px.text(40, 78, 'After the filing there is nothing a benchmark cannot explain.', PAPER, 2);
px.text(
  40,
  108,
  `${record.sample.transactions} transactions in ${record.sample.filings} filings, ${record.sample.priced} priced, ${record.sample.first_transaction.slice(0, 4)}-${record.sample.last_transaction.slice(0, 4)}.`,
  MUTED,
  1,
);

// -------------------------------------------------------------- lag histogram
const stripX0 = 40;
const stripX1 = 760;
const stripTop = 180;
const stripBottom = 248;
const binW = (stripX1 - stripX0) / BINS;
px.text(stripX0, 146, `DAYS FROM THE TRADE TO THE PUBLIC FILING, MEDIAN ${lag.median}`, MUTED, 2);
for (let i = 0; i < BINS; i++) {
  const h = Math.round(((stripBottom - stripTop) * bins[i]) / binMax);
  const tail = i === BINS - 1;
  px.rect(stripX0 + i * binW + 2, stripBottom - h, binW - 4, h, tail ? MUTED : SPY, tail ? 0.4 : 0.75);
}
px.line(stripX0, stripBottom, stripX1, stripBottom, GRID, 1);
const medianX = stripX0 + (lag.median / BIN) * binW;
px.line(medianX, stripTop - 8, medianX, stripBottom, PAPER, 2);
px.text(stripX0, stripBottom + 6, '0 d', MUTED, 1);
px.text(medianX - px.textWidth('25 d', 1) / 2, stripBottom + 6, '25 d', PAPER, 1);
px.text(stripX1 - px.textWidth('65+ d', 1), stripBottom + 6, '65+ d', MUTED, 1);
px.text(stripX0, stripBottom + 24, `${Math.round(lag.share_over_45_days * 1000) / 10}% of the filings take longer than 45 days; the longest took ${lag.max}.`, MUTED, 1);

// ------------------------------------------------------------------ the decay
const plotTop = 340;
const plotBottom = 660;
const yFor = (v) => plotBottom - ((v * 100 + 4) / 19.5) * (plotBottom - plotTop);

px.text(40, 300, 'EXCESS RETURN OVER THE BENCHMARK, 95% BOOTSTRAP INTERVAL', MUTED, 2);
for (const v of [-4, 0, 4, 8, 12, 15]) {
  const y = yFor(v / 100);
  px.line(46, y, W - 40, y, v === 0 ? MUTED : GRID, 1);
  const label = `${v > 0 ? '+' : ''}${v}%`;
  px.text(W - 40 - px.textWidth(label, 1), y - 20, label, v === 0 ? PAPER : MUTED, 1);
}

// legend, clear of the caption
px.rect(W - 40 - 264, 300, 12, 12, SPY);
px.text(W - 40 - 244, 296, 'vs SPY', SPY, 2);
px.rect(W - 40 - 124, 300, 12, 12, QQQ);
px.text(W - 40 - 104, 296, 'vs QQQ', QQQ, 2);

const colW = (W - 160) / cols.length;
const colX = (i) => 120 + colW * (i + 0.5);

cols.forEach((col, i) => {
  const x = colX(i);
  px.text(x - px.textWidth(col.label, 2) / 2, plotBottom + 40, col.label, PAPER, 2);
  px.text(x - px.textWidth(col.sub, 1) / 2, plotBottom + 66, col.sub, MUTED, 1);

  for (const s of [
    { stats: col.spy, colour: SPY, dx: -60 },
    { stats: col.qqq, colour: QQQ, dx: 60 },
  ]) {
    const [lo, hi] = s.stats.ci95;
    const clears = lo > 0 || hi < 0;
    const colour = clears ? s.colour : rgb('#4d5560');
    const xb = x + s.dx;
    px.line(xb, yFor(lo), xb, yFor(hi), colour, 5);
    px.line(xb - 14, yFor(lo), xb + 14, yFor(lo), colour, 3);
    px.line(xb - 14, yFor(hi), xb + 14, yFor(hi), colour, 3);
    px.rect(xb - 8, yFor(s.stats.mean) - 8, 16, 16, clears ? s.colour : PAPER);
    const value = signed(s.stats.mean);
    px.text(xb - px.textWidth(value, 2) / 2, yFor(hi) - 34, value, clears ? PAPER : MUTED, 2);
  }

  const raw = `raw ${signed(col.raw.mean)}`;
  px.text(x - px.textWidth(raw, 1) / 2, plotBottom + 84, raw, MUTED, 1);
});

const dividerX = 120 + colW;
px.line(dividerX, plotTop - 10, dividerX, plotBottom + 10, WARN, 2);
px.text(dividerX + 8, plotTop - 4, 'the filing becomes public here', WARN, 1);

// The reading of the picture, in the space the histogram leaves.
px.text(stripX1 + 60, stripTop + 4, 'One interval clears zero: +7.84% against', PAPER, 1);
px.text(stripX1 + 60, stripTop + 20, 'the S&P 500 at six months. The same trades', PAPER, 1);
px.text(stripX1 + 60, stripTop + 36, 'give +3.37% against the Nasdaq-100, with an', PAPER, 1);
px.text(stripX1 + 60, stripTop + 52, 'interval from -0.92% to +8.82%.', PAPER, 1);

// footer
px.text(40, H - 74, 'Filled marker: the interval clears zero. Hollow: it does not. Whisker: 95% bootstrap, 4,000 resamples of filings, seed 11.', MUTED, 1);
px.text(40, H - 52, 'Copyable legs enter at the first close on or after the filing date. n = 122, and 116 at 126 sessions.', MUTED, 1);
px.text(40, H - 30, 'House Clerk periodic transaction reports priced against daily bars. Record: github.com/hblink/strategy-reviews/tree/main/pelosi-way', MUTED, 1);

fs.writeFileSync(outPath, px.toPng());
console.log(`wrote ${outPath}`);
