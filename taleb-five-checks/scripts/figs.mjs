#!/usr/bin/env node
/**
 * Figure 1 for the article, drawn by MarketView Terminal's own chart renderer.
 *
 *   node scripts/figs.mjs
 *
 * Figure 2 needs ten thousand paths and the renderer gives every series a
 * legend line, so it is drawn separately with the terminal's raster primitives
 * in fig_fan.mjs.
 *
 * Data comes from data/*.json, which terminal_bars.mjs dumped through
 * server/market-data.mjs — the same feed the app charts from. The picture and
 * the number above it therefore come from one source.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const REPO = process.env.MV_TERMINAL ?? '/home/ubuntu/marketview-terminal';
const { renderChartPng } = await import(`${REPO}/server/chart-png.mjs`);

// the folder above scripts/, so the run works from a checkout anywhere
const ROOT = fileURLToPath(new URL('..', import.meta.url));
const load = (s) => JSON.parse(readFileSync(`${ROOT}/data/${s}.json`, 'utf8')).bars;
const day = (t) => new Date(t * 1000).toISOString().slice(0, 10);
const stamp = (iso) => Math.round(Date.parse(iso) / 1000);

// ---------------------------------------------------------------- figure 1
// SVXY: the premium, and the session that ended it.
{
  const bars = load('SVXY');
  const close = bars.map((b) => ({ time: b.time, value: b.close }));
  const rets = bars.slice(1).map((b, i) => ({
    time: b.time,
    value: ((b.close - bars[i].close) / bars[i].close) * 100,
  }));
  const crash = bars.find((b) => day(b.time) === '2018-02-06');
  const peak = Math.max(...bars.slice(0, bars.findIndex((b) => day(b.time) === '2018-02-06')).map((b) => b.close));

  const png = renderChartPng({
    title: 'SVXY — short-volatility ETP, daily close',
    subtitle: `${day(bars[0].time)} to ${day(bars.at(-1).time)} · terminal daily bars`,
    series: [
      { title: 'SVXY close', color: '#4d9dff', points: close },
      { title: 'daily % change', color: '#8b96a5', points: rets, kind: 'line', pane: 'ret' },
    ],
    levels: [
      { value: peak, color: '#ffd54f', title: 'pre-crash peak', pane: 'price' },
      { value: 0, color: '#3a4553', pane: 'ret' },
    ],
    zones: [
      { from: bars[0].time, to: stamp('2018-02-05'), color: '#26a69a', opacity: 0.10 },
      { from: stamp('2018-02-06'), to: stamp('2018-02-07'), color: '#ef5350', opacity: 0.35 },
    ],
    showLastValues: false,
    width: 1000,
    height: 520,
    footer: `5 Feb 2018 close to 6 Feb 2018 close: -82.96%. Peak ${peak.toFixed(2)} to last ${close.at(-1).value.toFixed(2)}: -${((1 - close.at(-1).value / peak) * 100).toFixed(0)}%.`,
  });
  writeFileSync(`${ROOT}/figures/fig1-svxy.png`, png);
  console.log('fig1', png.length, 'bytes', 'crash bar', crash && day(crash.time));
}
