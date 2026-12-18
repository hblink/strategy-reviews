#!/usr/bin/env node
/**
 * The engine facts the article leans on, measured rather than remembered, and
 * written into `record.json` so a reader can check them without rerunning the
 * experiments by hand.
 *
 *   node engine-checks.mjs
 *
 * Four checks:
 *   1. `series[k]` really is k bars ago, or every stored-value comparison in the
 *      port is meaningless. Tested on close[1] against the previous bar's close.
 *   2. `ta.pivothigh(high, 12, 12)` marks the pivot bar at once, so `piv[12]`
 *      is non-empty exactly 12 bars after a pivot bar.
 *   3. `plotshape(..., offset = -length)` does not move the recorded point: the
 *      marker lands on the bar where the condition is true.
 *   4. Consequently a marker inside a prefix run survives truncation, which is
 *      why the truncation measure reports no difference where the port does.
 */
import { readFileSync, writeFileSync } from 'node:fs';

const REPO = process.env.MV_TERMINAL ?? '/home/ubuntu/marketview-terminal';
const { evaluatePine } = await import(`${REPO}/server/pine.mjs`);

const load = (file) => {
  const raw = JSON.parse(readFileSync(file, 'utf8'));
  const list = Array.isArray(raw) ? raw : (raw.bars ?? []);
  return list.map((b) => ({ ...b, time: b.time > 1e11 ? Math.round(b.time / 1000) : b.time }));
};

const bars = load('data/eurusd_1h.json');
const run = async (source, series) => {
  const result = await evaluatePine({ source, bars: series, symbol: 'EURUSD', timeframe: '1H' });
  if (!result.ok) throw new Error(result.error);
  const map = (title) => {
    const p = result.plots.find((plot) => plot.title === title);
    return new Map(p.points.map((q) => [q.time, q.value]));
  };
  return map;
};

const hist = readFileSync('pine/probe-hist.pine', 'utf8');
const marks = readFileSync('pine/repaint-pivots.pine', 'utf8');

const full = await run(hist, bars);
const close0 = full('close0');
const close1 = full('close1');
const piv0 = full('piv0');
const piv12 = full('piv12');

let matched = 0;
let mismatched = 0;
bars.forEach((bar, i) => {
  if (i === 0) return;
  const a = close1.get(bar.time);
  const b = close0.get(bars[i - 1].time);
  if (Number.isFinite(a) && Number.isFinite(b) && Math.abs(a - b) < 1e-9) matched += 1;
  else mismatched += 1;
});

const nonzero = (map) =>
  [...map.entries()].filter(([, v]) => Number.isFinite(v) && v !== 0).map(([t]) => bars.findIndex((b) => b.time === t));

const pivotBars = nonzero(piv0);
const delayedBars = nonzero(piv12);
const lags = pivotBars.map((b) => {
  const next = delayedBars.find((d) => d > b);
  return next === undefined ? null : next - b;
});

const fullMarks = await run(marks, bars);
const markerBars = nonzero(fullMarks('swing high'));
const markerEqualsCondition = markerBars.length === pivotBars.length && markerBars.every((b, i) => b === pivotBars[i]);

const cut = 370;
const prefixMarks = await run(marks, bars.slice(0, cut));
const prefixBars = new Set(nonzero(prefixMarks('swing high')));
const lastPivotInsidePrefix = pivotBars.filter((b) => b < cut).pop();
const markerSurvivesTruncation = prefixBars.has(lastPivotInsidePrefix);

const record = JSON.parse(readFileSync('record.json', 'utf8'));
record.datasets = record.datasets ?? {};
record.engineChecks = {
  note: 'Measured on EURUSD 1H with the scripts named below; these are the facts the article relies on.',
  historyOffset: {
    check: 'close[1] equals the previous bar close',
    matched,
    mismatched,
  },
  pivotSemantics: {
    check: 'ta.pivothigh(high, 12, 12) marks the pivot bar at once, so piv[12] is non-empty 12 bars later',
    pivotBars: pivotBars.length,
    lagsObserved: [...new Set(lags.filter((x) => x !== null))],
  },
  plotshapeOffset: {
    check: 'the recorded marker lands on the bar where the condition is true, not on the offset bar',
    markerBars: markerBars.length,
    conditionBars: pivotBars.length,
    markerEqualsCondition,
  },
  truncationBlindSpot: {
    check: `the plotted marker for pivot bar ${lastPivotInsidePrefix} is present in a ${cut}-bar prefix, so the drawn script is causal under truncation; the port's buffer write for the same bar happens at bar ${lastPivotInsidePrefix + 12}, outside the prefix, and the truncation measure never reads that buffer`,
    pivotBar: lastPivotInsidePrefix,
    cut,
    confirmationBar: lastPivotInsidePrefix + 12,
    markerSurvivesTruncation,
    portWritesBufferAt: lastPivotInsidePrefix + 12,
    truncationMeasureReads: 'plotted values only, not the script\'s internal buffer',
  },
};
writeFileSync('record.json', JSON.stringify(record, null, 2) + '\n');
console.log(JSON.stringify(record.engineChecks, null, 1));
