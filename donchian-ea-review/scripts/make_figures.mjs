#!/usr/bin/env node
// Figures for the Donchian EA review. Data: the terminal's own series. Renderers: the
// terminal's own (renderPinePng / renderChartPng / Raster). Nothing is re-plotted by hand.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const T = '/home/papa/marketview-terminal';
const { evaluatePine, renderPinePng } = await import(`${T}/server/pine.mjs`);
const { renderChartPng } = await import(`${T}/server/chart-png.mjs`);
const { Raster, rgb } = await import(`${T}/server/png.mjs`);

mkdirSync(join(ROOT, 'figures'), { recursive: true });
const src = readFileSync(join(ROOT, 'pine/channel-breakout.pine'), 'utf8');
const bars = JSON.parse(readFileSync(join(ROOT, 'data/GC_F_1h.json'), 'utf8')).bars;

// ---- Figure 1: the port on GC=F 1h, last 420 bars of the run (trades, channel, stop)
const r = await evaluatePine({ source: src, bars, symbol: 'GC=F', timeframe: '1h', allowStrategy: true, inputs: { InpMode: 'As written (live ATR)' } });
if (!r.ok) throw new Error(r.error);
const png = renderPinePng(r, bars, { width: 1200, height: 720, limit: 420 });
writeFileSync(join(ROOT, 'figures/fig1-gold-1h-port.png'), png);
console.log('fig1', png.length);

// ---- Figure 2: equity curve, the 2-year run
const eq = r.strategy.equity;
console.log('equity sample', JSON.stringify(eq[0]), JSON.stringify(eq[eq.length - 1]));
const points = eq.map((p) => ({ time: p.time, value: p.value }));
const eqPng = renderChartPng({
  title: 'Channel Breakout EA - GC=F 1H, 0.5% risk, default inputs',
  subtitle: 'start 10,000 -> 12,852 | 286 trades | PF 1.32 | max DD 9.8% | 18 Dec 2024 - 18 Dec 2026',
  series: [{ title: 'Equity', color: '#4d9dff', points, width: 2 }],
  width: 1200, height: 560,
  footer: 'MarketView Terminal | Channel Breakout EA port (MQL5 code 78886) | data: Yahoo GC=F 1h',
});
writeFileSync(join(ROOT, 'figures/fig2-equity-gold-1h.png'), eqPng);
console.log('fig2', eqPng.length);

// ---- Figure 3: result summary by market and mode (Raster bars from record-raw.json)
const raw = JSON.parse(readFileSync(join(ROOT, 'record-raw.json'), 'utf8'));
const order = ['GC=F_1h', 'GC=F_1D', 'NQ=F_1h', 'SPY_1D', 'BTC-USD_1h', 'EURUSD=X_1h'];
const names = { 'GC=F_1h': 'GC=F 1H 2y', 'GC=F_1D': 'GC=F 1D 10y', 'NQ=F_1h': 'NQ=F 1H 2y', 'SPY_1D': 'SPY 1D 10y', 'BTC-USD_1h': 'BTC-USD 1H 2y', 'EURUSD=X_1h': 'EURUSD 1H 2y' };
const rows = order.map((k) => {
  const w = raw.runs.find((x) => x.dataset === k && x.mode === 'as-written');
  const d = raw.runs.find((x) => x.dataset === k && x.mode === 'as-described');
  return { key: k, name: names[k], pf: w.stats.profitFactor, dd: w.stats.maxDrawdownPct, ret: w.stats.returnPct, trades: w.trades, pfD: d.stats.profitFactor, trD: d.trades };
});
const W = 1200, H = 96 + rows.length * 62 + 34;
const cv = new Raster(W, H, rgb('#0d1117'));
cv.text(16, 14, 'CHANNEL BREAKOUT EA - PROFIT FACTOR BY MARKET, DEFAULT INPUTS, 0.5% RISK', rgb('#e6edf3'), 1);
cv.text(16, 34, 'amber = as written (R from the latest ATR)  |  blue = as described (R frozen at entry)  |  grey line = 1.00 break-even', rgb('#9aa7b8'), 1);
const bx = 300, bw = 470;
const maxPF = 2.5;
for (let i = 0; i < rows.length; i++) {
  const y = 66 + i * 62;
  const r0 = rows[i];
  cv.text(16, y + 10, r0.name, rgb('#e6edf3'), 1);
  const wpx = Math.max(2, Math.round((r0.pf / maxPF) * bw));
  cv.rect(bx, y, wpx, 18, r0.pf >= 1 ? rgb('#ff9f2e') : rgb('#ef5350'));
  const dpx = Math.max(2, Math.round((r0.pfD / maxPF) * bw));
  cv.rect(bx, y + 22, dpx, 10, rgb('#4d9dff'));
  cv.text(bx + bw + 20, y + 6, `PF ${r0.pf.toFixed(2)} | ${r0.trades} trades | ret ${(r0.ret * 100).toFixed(1)}% | DD ${(r0.dd * 100).toFixed(1)}%`, rgb('#e6edf3'), 1);
  const x1 = bx + Math.round((1.0 / maxPF) * bw);
  cv.rect(x1, y - 4, 1, 40, rgb('#9aa7b8'));
}
cv.text(16, H - 22, 'MarketView Terminal | native strategy broker, no commission | data: Yahoo via terminal', rgb('#9aa7b8'), 1);
writeFileSync(join(ROOT, 'figures/fig3-pf-by-market.png'), cv.toPng());
console.log('fig3', rows.length);
