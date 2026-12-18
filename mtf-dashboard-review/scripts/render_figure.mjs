#!/usr/bin/env node
// Render one illustrative figure: same table and same numbers as the port, but
// without the hidden plot() calls, because the raster renderer draws them as
// clamped vertical strokes over the candles.
//
//   node scripts/render_figure.mjs <bars.json> <symbol> <timeframe> <mode> <out.png> [source.pine]
import { readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';

const [file, symbol, timeframe, mode, out, src = 'pine/mtf-panel-figure.pine'] = process.argv.slice(2);
const TERMINAL = resolve(process.env.MV_TERMINAL ?? join(homedir(), 'marketview-terminal'));
const { evaluatePine, renderPinePng } = await import(`${TERMINAL}/server/pine.mjs`);

const raw = JSON.parse(readFileSync(file, 'utf8'));
const list = Array.isArray(raw) ? raw : (raw.bars ?? raw.data ?? []);
const bars = list
  .map((b) => ({ ...b, time: b.time > 1e11 ? Math.round(b.time / 1000) : b.time }))
  .sort((a, b) => a.time - b.time);

const result = await evaluatePine({
  source: readFileSync(src, 'utf8'),
  bars,
  symbol,
  timeframe,
  inputs: { mode },
});
if (!result.ok) {
  console.error(result.error);
  process.exit(1);
}
writeFileSync(out, renderPinePng(result, bars, { width: 1200, height: 720 }));
console.log(`${out}: ${bars.length} bars, ${result.tables.length} tables`);
