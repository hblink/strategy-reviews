#!/usr/bin/env node
// pine_batch.mjs — arena-local batch Pine runner.
//
// The arena's delta-pulse book shells out to:
//   node <pine_batch.mjs> --plan plan.json --pine script.pine --out runs.json
// and reads runs[0].plots[].{title, points[{time, value}]} back. The original
// runner lived in the sandbox that built the arena; this one answers the same
// CLI on the MarketView Terminal Pine engine (server/pine.mjs) so the daily
// rebalance runs on whatever host owns the clock.
import { readFileSync, writeFileSync } from 'node:fs';
import { evaluatePine } from '/home/papa/marketview-terminal/server/pine.mjs';

const args = process.argv.slice(2);
const flag = (name) => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : null;
};
const planPath = flag('--plan');
const pinePath = flag('--pine');
const outPath = flag('--out');
if (!planPath || !pinePath || !outPath) {
  console.error('usage: pine_batch.mjs --plan plan.json --pine script.pine --out runs.json');
  process.exit(2);
}
const plan = JSON.parse(readFileSync(planPath, 'utf8'));
const source = readFileSync(pinePath, 'utf8');

const runs = [];
for (const ds of plan.datasets ?? []) {
  const raw = JSON.parse(readFileSync(ds.file, 'utf8'));
  const list = Array.isArray(raw) ? raw : raw.bars ?? [];
  const bars = list.map((b) => ({
    ...b,
    time: b.time > 1e11 ? Math.round(b.time / 1000) : b.time,
  }));
  for (const variant of plan.variants ?? [{ name: 'default', inputs: {} }]) {
    const res = await evaluatePine({
      source,
      bars,
      symbol: ds.symbol ?? 'TEST',
      timeframe: ds.timeframe ?? '1h',
      inputs: variant.inputs ?? {},
    });
    if (!res.ok) {
      console.error(`refused: ${res.error}`);
      process.exit(1);
    }
    runs.push({
      dataset: ds,
      variant: variant.name,
      inputs: variant.inputs ?? {},
      ok: true,
      bars: bars.length,
      firstBar: bars.length ? new Date(bars[0].time * 1000).toISOString().slice(0, 10) : null,
      lastBar: bars.length ? new Date(bars[bars.length - 1].time * 1000).toISOString().slice(0, 10) : null,
      plots: (res.plots ?? []).map((p) => ({
        title: p.title,
        points: (p.points ?? []).map((pt) => ({ time: pt.time, value: pt.value })),
      })),
    });
  }
}
writeFileSync(outPath, JSON.stringify({ generatedAt: new Date().toISOString(), runs }));
console.log(`pine_batch: ${runs.length} run(s), ${runs[0]?.plots?.length ?? 0} plots, ${runs[0]?.bars ?? 0} bars`);
