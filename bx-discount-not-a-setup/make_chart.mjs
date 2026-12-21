/**
 * The article figure, drawn by the terminal's own SVG chart renderer.
 *
 * Data: `server/market-data.mjs` (Yahoo weekly/monthly). Indicators:
 * `shared/indicators.mjs`. Picture: `renderChartImage` from
 * `server/chart-image.mjs`, which is the renderer the Telegram chat uses —
 * axes, volume strip and 16px type, unlike the older bitmap chart.
 *
 *   node make-chart2.mjs SPY
 */
import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const REPO = process.env.MVT_REPO ?? '/home/ubuntu/marketview-terminal';
const { fetchBarsFor } = await import(pathToFileURL(`${REPO}/server/market-data.mjs`).href);
const { rsi, sma, atr } = await import(pathToFileURL(`${REPO}/shared/indicators.mjs`).href);
const { renderChartImage } = await import(pathToFileURL(`${REPO}/server/chart-image.mjs`).href);

const symbol = (process.argv[2] ?? 'SPY').toUpperCase();
const LIMIT = 260;          // five years of weekly bars
const BAND_PERIOD = 20;
const BAND_MULT = 1.5;

const byTime = (points) => {
  const map = new Map();
  for (const p of points ?? []) if (Number.isFinite(p?.value)) map.set(p.time, p.value);
  return map;
};

function smaOfPoints(points, period) {
  const out = [];
  for (let i = period - 1; i < points.length; i++) {
    let sum = 0;
    for (let j = i - period + 1; j <= i; j++) sum += points[j].value;
    out.push({ time: points[i].time, value: sum / period });
  }
  return out;
}

const weekly = await fetchBarsFor(symbol, '1W');
const monthly = await fetchBarsFor(symbol, '1M');
if (!weekly?.bars?.length || !monthly?.bars?.length) {
  console.error(`${symbol}: no weekly or monthly bars`);
  process.exit(1);
}

const bars = weekly.bars.slice(-LIMIT);
const allWeekly = weekly.bars;
const middleAll = byTime(sma(allWeekly, BAND_PERIOD));
const atrAll = byTime(atr(allWeekly, BAND_PERIOD));

const upper = [];
const lower = [];
const mid = [];
for (const bar of bars) {
  const m = middleAll.get(bar.time);
  const a = atrAll.get(bar.time);
  if (!Number.isFinite(m) || !Number.isFinite(a)) {
    upper.push(null); lower.push(null); mid.push(null);
    continue;
  }
  upper.push(m + BAND_MULT * a);
  lower.push(m - BAND_MULT * a);
  mid.push(m);
}

// BX: monthly RSI(14) against its own 14-period SMA, carried onto weekly bars.
const monthlyRsi = rsi(monthly.bars, 14);
const monthlySma = byTime(smaOfPoints(monthlyRsi, 14));
const monthlyState = [];
for (const p of monthlyRsi) {
  const s = monthlySma.get(p.time);
  if (Number.isFinite(s)) monthlyState.push({ time: p.time, green: p.value > s });
}

function bxAt(time) {
  let state = null;
  for (const m of monthlyState) {
    if (m.time <= time) state = m.green;
    else break;
  }
  return state;
}

const entryPoints = new Array(bars.length).fill(null);
const skipPoints = new Array(bars.length).fill(null);
const signals = [];
const skips = [];
let lastSignal = -Infinity;

// Index within the full weekly series, so the "one trade at a time" gap is
// measured in weeks and not in the visible window.
const fullIndex = new Map(allWeekly.map((b, i) => [b.time, i]));
bars.forEach((bar, i) => {
  const m = middleAll.get(bar.time);
  if (!Number.isFinite(m)) return;
  if (!(bar.low <= m && bar.high >= m)) return;
  const green = bar.close > m;
  const bx = bxAt(bar.time);
  const idx = fullIndex.get(bar.time);
  if (green && bx === true) {
    if (idx - lastSignal < 8) return;
    lastSignal = idx;
    entryPoints[i] = bar.low;
    signals.push({ time: bar.time, date: new Date(bar.time * 1000).toISOString().slice(0, 10), close: bar.close });
  } else if (green && bx === false) {
    skipPoints[i] = bar.high;
    skips.push({ time: bar.time, date: new Date(bar.time * 1000).toISOString().slice(0, 10), close: bar.close });
  }
});

const spec = {
  symbol,
  name: `${symbol} weekly`,
  timeframe: '1W',
  bars,
  quote: {
    source: 'yahoo',
    asOf: bars.at(-1).time * 1000,
    changePct: ((bars.at(-1).close / bars[0].close) - 1) * 100,
    status: 'weekly close · 5y span',
  },
  overlays: [
    { title: `band ±${BAND_MULT} ATR`, color: '#4d9dff', points: upper, thin: true },
    { title: '', color: '#4d9dff', points: lower, thin: true },
    { title: `SMA ${BAND_PERIOD}`, color: '#f0b429', points: mid },
  ],
  band: { upper, lower, color: '#4d9dff' },
  indicator: { kind: 'volume', title: 'Volume' },
  volumeStrip: false,
  rightPadBars: 6,
  markers: [
    { points: entryPoints, color: '#26a69a', text: 'entry' },
    { points: skipPoints, color: '#ef5350', text: 'skip', above: true },
  ],
};

const png = await renderChartImage(spec, { width: 1200, height: 760 });
writeFileSync(new URL('./chart.png', import.meta.url), png);
console.log('entries:', signals.length, 'skips:', skips.length);
console.log('recent entries:', signals.slice(-4));
console.log('recent skips:', skips.slice(-3));
writeFileSync(new URL('./signals.json', import.meta.url), JSON.stringify({ signals, skips }, null, 2));
