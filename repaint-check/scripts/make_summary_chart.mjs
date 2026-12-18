/**
 * The same test, three markets, drawn as one picture.
 *
 * Every bar is read from `record.json`, which `run-record.mjs` wrote by running
 * the Pine port through MarketView Terminal's engine. The picture is drawn with
 * the terminal's own raster renderer (`server/png.mjs`): a flat RGB buffer, a
 * bitmap font, rectangles and lines. Nothing is re-estimated to make a nicer
 * shape.
 *
 * Left block: the control, a moving average of closed prices, which cannot
 * change after its bar closes. Right block: the ZigZag-style buffer that writes
 * a confirmed swing back onto the bar it belongs to. The two verdicts are the
 * point of the picture: 0 changed bars is not a claim of quality, it is the
 * smoke test the original tool ships with.
 *
 * Usage: node make_summary_chart.mjs [record.json] [out.png]
 */
import fs from 'node:fs';
import path from 'node:path';
import { Raster, rgb } from '/home/ubuntu/marketview-terminal/server/png.mjs';

const here = path.dirname(new URL(import.meta.url).pathname);
const record = JSON.parse(fs.readFileSync(process.argv[2] ?? path.join(here, 'record.json'), 'utf8'));
const outPath = process.argv[3] ?? path.join(here, 'figures', 'repaint-summary.png');

const W = 1400;
const H = 920;
const INK = rgb('#0d1117');
const PAPER = rgb('#e6edf3');
const MUTED = rgb('#8b949e');
const GRID = rgb('#21262d');
const PANEL = rgb('#161b22');
const CONTROL = rgb('#58a6ff');
const REPAINT = rgb('#f0883e');

const px = new Raster(W, H, INK);
const text = (x, y, s, colour = PAPER, scale = 2) => px.text(x, y, s, colour, scale);

// --- title -----------------------------------------------------------------
text(56, 36, 'THE SAME TEST, THREE MARKETS', PAPER, 3);
text(56, 96, 'RepaintCheck, ported from MT5 to Pine and run on MarketView Terminal bars', MUTED, 2);
px.line(56, 148, W - 56, 148, GRID);

const control = record.rows.filter((r) => r.mode.includes('control'));
const writeback = record.rows.filter((r) => r.mode.includes('write-back'));

const LX = 56;
const RXX = 720;
const HEAD = 190;

text(LX, HEAD, 'CONTROL', CONTROL, 3);
text(LX, HEAD + 58, 'moving average of closed prices', MUTED, 2);
text(RXX, HEAD, 'ZIGZAG-STYLE WRITE-BACK', REPAINT, 3);
text(RXX, HEAD + 58, 'a swing written back onto its bar', MUTED, 2);

const ROW0 = 330;
const STEP = 112;
const BARW = 360;
const maxPct = 6;

const drawRow = (x, i, row, colour) => {
  const y = ROW0 + i * STEP;
  text(x, y, `${row.symbol} ${row.timeframe}`, PAPER, 2);
  text(x, y + 40, `${row.changedAfterClose} of ${row.closedBarsChecked} closed bars changed`, MUTED, 2);
  px.rect(x, y + 84, BARW, 10, GRID);
  const filled = Math.round((row.changedPct / maxPct) * BARW);
  if (filled > 0) px.rect(x, y + 84, filled, 10, colour);
  text(x + BARW + 16, y + 76, `${row.changedPct.toFixed(2)}%`, colour, 2);
};

control.forEach((row, i) => drawRow(LX, i, row, CONTROL));
writeback.forEach((row, i) => drawRow(RXX, i, row, REPAINT));

// --- the two verdicts ------------------------------------------------------
const vy = ROW0 + 2 * STEP + 130;
px.rect(LX, vy, 600, 92, PANEL);
text(LX + 20, vy + 16, 'verdict', MUTED, 2);
text(LX + 20, vy + 52, 'nothing changed after the close', CONTROL, 2);
px.rect(RXX, vy, 624, 92, PANEL);
text(RXX + 20, vy + 16, 'verdict', MUTED, 2);
text(RXX + 20, vy + 52, 'the buffer repaints, once per swing', REPAINT, 2);

// --- footer ----------------------------------------------------------------
px.line(56, H - 104, W - 56, H - 104, GRID);
text(56, H - 84, `window ${record.rows[0].window} · pivot depth ${record.rows[0].pivotDepth} · tolerance 1e-10 relative`, MUTED, 2);
text(56, H - 48, `bars and engine: MarketView Terminal · record ${record.generatedAt.slice(0, 10)}`, MUTED, 2);

fs.writeFileSync(outPath, px.toPng());
console.log(`wrote ${outPath}`);
