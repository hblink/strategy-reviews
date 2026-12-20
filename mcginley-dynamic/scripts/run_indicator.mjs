#!/usr/bin/env node
/**
 * Compile and run an indicator() through MarketView Terminal's Pine engine, then
 * render it to a PNG with the repo's own renderer.
 *
 *   node run_indicator.mjs pine/mcginley_dynamic.pine /tmp/btc.json BTC-USD 1D out.png
 *
 * Prints ok/error, the plot titles, and the last few values so the number can be
 * checked against a Python reference rather than against the picture.
 */
import { readFileSync, writeFileSync } from 'node:fs';

const [scriptPath, barsPath, symbol = 'TEST', timeframe = '1D', outPath] = process.argv.slice(2);
const REPO = process.env.MV_TERMINAL ?? '/home/ubuntu/marketview-terminal';
const { evaluatePine, renderPinePng } = await import(`${REPO}/server/pine.mjs`);

const source = readFileSync(scriptPath, 'utf8');
const raw = JSON.parse(readFileSync(barsPath, 'utf8'));
const list = Array.isArray(raw) ? raw : (raw.bars ?? []);
const bars = list.map((b) => ({ ...b, time: b.time > 1e11 ? Math.round(b.time / 1000) : b.time }));

const result = await evaluatePine({ source, bars, symbol, timeframe });
if (!result.ok) {
  console.error(`refused: ${result.error}`);
  process.exit(1);
}
const plots = result.plots ?? [];
console.log(`ok: ${plots.length} plots, ${bars.length} bars`);
for (const p of plots) {
  const values = (p.points ?? []).map((q) => q.value).filter((v) => v !== null && v !== undefined);
  const tail = values.slice(-3);
  console.log(`  ${p.title ?? p.name}  n=${values.length}  last3=${JSON.stringify(tail)}`);
}
if (outPath) {
  const png = await renderPinePng(result, bars, { width: 1200, height: 720, limit: 400 });
  writeFileSync(outPath, png);
  console.log(`wrote ${outPath} (${png.length} bytes)`);
}
