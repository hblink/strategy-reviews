#!/usr/bin/env node
/**
 * Figure 2, drawn with MarketView Terminal's raster primitives (server/png.mjs)
 * in the chart renderer's own palette and bitmap font.
 *
 * The chart renderer draws one legend line per series, so ten thousand lives
 * cannot go through it. A percentile fan can: five lines and three bands.
 *
 *   node pipeline/fig_fan.mjs
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const REPO = process.env.MV_TERMINAL ?? '/home/ubuntu/marketview-terminal';
const { Raster, rgb } = await import(`${REPO}/server/png.mjs`);

// the folder above scripts/, so the run works from a checkout anywhere
const ROOT = fileURLToPath(new URL('..', import.meta.url));
const sim = JSON.parse(readFileSync(`${ROOT}/records/sim.json`, 'utf8'));
const fan = sim.fan['100'];
const curve = sim.svxy_curve[0];
const tenth = sim.svxy_curve[3];

const BG = rgb('#0d1117');
const PANEL = rgb('#0f141c');
const GRID = rgb('#1c2531');
const AXIS = rgb('#5d6875');
const TEXT = rgb('#d7dee8');
const DIM = rgb('#8b96a5');
const RED = rgb('#ef5350');
const BLUE = rgb('#4d9dff');
const GREY = rgb('#78848f');
const GOLD = rgb('#ffd54f');

const W = 1000;
const H = 560;
const padLeft = 68;
const padRight = 44;
const padTop = 56;
const padBottom = 62;
const plotW = W - padLeft - padRight;
const plotH = H - padTop - padBottom;
const YMAX = 2.4;

const canvas = new Raster(W, H, BG);
canvas.rect(0, 0, W, 44, PANEL);
canvas.text(12, 10, 'TEN THOUSAND LIVES OF ONE TRADE, 250 BETS EACH, ALL CAPITAL AT RISK', TEXT, 1);
canvas.text(12, 26, 'the same daily returns, resampled · nothing changes but how much is bet', DIM, 1);

const yOf = (v) => padTop + plotH - (Math.min(Math.max(v, 0), YMAX) / YMAX) * plotH;
const xOf = (i) => padLeft + (i / (fan['50'].length - 1)) * plotW;

// grid + axis
for (const v of [0, 0.5, 1, 1.5, 2]) {
  const y = Math.round(yOf(v));
  canvas.line(padLeft, y, padLeft + plotW, y, GRID, 1);
  const label = v.toFixed(1);
  canvas.text(padLeft - 8 - canvas.textWidth(label), y - 3, label, AXIS, 1);
}
for (const bets of [0, 50, 100, 150, 200, 250]) {
  const x = Math.round(xOf(bets * ((fan['50'].length - 1) / 250)));
  canvas.line(x, padTop, x, padTop + plotH, GRID, 1);
  const label = String(bets);
  canvas.text(x - canvas.textWidth(label) / 2, padTop + plotH + 8, label, AXIS, 1);
}

// the fan, column by column, filled rather than striped
for (let x = padLeft; x < padLeft + plotW; x++) {
  const i = Math.round(((x - padLeft) / plotW) * (fan['50'].length - 1));
  const at = (q) => Math.round(yOf(fan[q][i]));
  const y95 = at('95'), y75 = at('75'), y50 = at('50'), y25 = at('25'), y5 = at('5');
  canvas.rect(x, y75, 1, Math.max(1, y95 - y75), GREY, 0.55);
  canvas.rect(x, y25, 1, Math.max(1, y75 - y25), BLUE, 0.55);
  canvas.rect(x, y5, 1, Math.max(1, y25 - y5), RED, 0.55);
  canvas.rect(x, y50, 1, 2, TEXT, 0.95);
}

// ruin line
const yr = Math.round(yOf(0.1));
for (let x = padLeft; x < padLeft + plotW; x += 6) canvas.line(x, yr, x + 2, yr, GOLD, 1);

canvas.strokeRect(padLeft - 1, padTop - 1, plotW + 2, plotH + 2, GRID, 1);

// callouts
const note = (x, y, str, color) => canvas.text(x, y, str, color, 1);
note(padLeft + 12, Math.round(yOf(curve.p95)) - 13, `95th percentile  ${curve.p95}x`, DIM);
note(padLeft + 12, Math.round(yOf(curve.median)) - 13, `median  ${curve.median}x`, TEXT);
note(padLeft + 12, Math.round(yOf(curve.p05)) - 13, `5th percentile  ${curve.p05}x`, RED);
note(padLeft + plotW - canvas.textWidth('ruin: under 10% of start') - 10, yr - 24,
  'ruin: under 10% of start', GOLD);

canvas.text(padLeft, H - 32,
  `${curve.ruined} of 10,000 lives ended under the line. At a tenth of the capital at risk, ${tenth.ruined} of 10,000 did.`,
  TEXT, 1);
canvas.text(padLeft, H - 18,
  'Multiple of starting capital. Bands: 5th-25th, 25th-75th, 75th-95th percentile.', DIM, 1);

writeFileSync(`${ROOT}/figures/fig2-fan.png`, canvas.toPng());
console.log('wrote fig2-fan.png', curve.ruined, tenth.ruined);
