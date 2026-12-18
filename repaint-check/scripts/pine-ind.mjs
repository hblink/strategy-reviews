#!/usr/bin/env node
/**
 * Run an indicator() script through MarketView Terminal's own Pine engine and
 * print what the engine produced: plots, tables, labels, and the value of each
 * plot on the last bar. Optionally render the chart PNG.
 *
 *   node pine-ind.mjs <script.pine> <bars.json> [symbol] [timeframe] [out.png]
 */
import { readFileSync, writeFileSync } from 'node:fs';

const REPO = process.env.MV_TERMINAL ?? '/home/ubuntu/marketview-terminal';
const args = process.argv.slice(2);
const inputFlag = args.indexOf('--inputs');
const inputsJson = inputFlag >= 0 ? args.splice(inputFlag, 2)[1] : '{}';
const [scriptPath, barsPath, symbol = 'TEST', timeframe = '1H', outPath] = args;
if (!scriptPath || !barsPath) {
  console.error('usage: node pine-ind.mjs <script.pine> <bars.json> [symbol] [timeframe] [out.png]');
  process.exit(2);
}
const inputs = JSON.parse(inputsJson);

const { evaluatePine, renderPinePng } = await import(`${REPO}/server/pine.mjs`);
const source = readFileSync(scriptPath, 'utf8');
const raw = JSON.parse(readFileSync(barsPath, 'utf8'));
const list = Array.isArray(raw) ? raw : (raw.bars ?? []);
const bars = list.map((b) => ({ ...b, time: b.time > 1e11 ? Math.round(b.time / 1000) : b.time }));

const result = await evaluatePine({ source, bars, symbol, timeframe, inputs });
if (!result.ok) {
  console.error(`refused: ${result.error}`);
  process.exit(1);
}
if (result.inputWarnings?.length) console.log(`input warnings: ${JSON.stringify(result.inputWarnings)}`);

console.log(`bars ${bars.length}  plots ${result.plots.length}  tables ${result.tables?.length ?? 0}  labels ${result.labels.length}  lines ${result.lines.length}`);
for (const p of result.plots) {
  const last = p.points[p.points.length - 1];
  console.log(`  plot "${p.title}" n=${p.points.length} last=${last ? last.value : 'n/a'}`);
}
for (const t of result.tables ?? []) {
  console.log(`  table ${JSON.stringify(t)}`);
}
const truth = result.truth ?? result.meta ?? null;
if (truth) console.log(`  meta ${JSON.stringify(truth).slice(0, 400)}`);

if (outPath) {
  const png = renderPinePng(result, bars, { width: 1400, height: 780 });
  writeFileSync(outPath, png);
  console.log(`png -> ${outPath}`);
}
