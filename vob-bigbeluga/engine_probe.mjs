// Minimal probes: which constructs does the engine actually honour?
import fs from 'node:fs';
import path from 'node:path';
import { evaluatePine } from '/home/ubuntu/marketview-terminal/server/pine.mjs';

const dir = path.dirname(new URL(import.meta.url).pathname);
const bars = JSON.parse(fs.readFileSync('/tmp/es5m.json', 'utf8')).slice(0, 500);

const cases = {
  'plot only': `//@version=6
indicator("p", overlay=true)
plot(close)`,
  'plot + fill': `//@version=6
indicator("f", overlay=true)
p1 = plot(close, display=display.none)
p2 = plot(open, display=display.none)
fill(p1, p2, color.new(color.red, 50))`,
  'line.new on last bar': `//@version=6
indicator("l", overlay=true)
if barstate.islast
    line.new(bar_index - 20, low, bar_index, low, color=color.red, width=2)`,
  'UDT + array of UDT': `//@version=6
indicator("u", overlay=true)
type level
    int indx
    float upper
var arr = array.new<level>()
if barstate.islast
    arr.push(level.new(bar_index, high))
plot(arr.size())`,
  'linefill': `//@version=6
indicator("lf", overlay=true)
var l1 = line.new(0, 1, 1, 1)
var l2 = line.new(0, 2, 1, 2)
linefill.new(l1, l2, color.new(color.red, 80))
plot(close)`,
  'color.from_gradient': `//@version=6
indicator("g", overlay=true)
d = ta.ema(close, 18) - ta.ema(close, 5)
c = color.from_gradient(d, 0, ta.highest(d, 100), color(na), color.purple)
plot(d, color=c)`,
  'label.new': `//@version=6
indicator("lb", overlay=true)
if barstate.islast
    label.new(bar_index, high, "x", style=label.style_label_left, color=color(na))`,
};

const report = {};
for (const [name, src] of Object.entries(cases)) {
  try {
    const r = await evaluatePine({ source: src, bars, symbol: 'ES', timeframe: '5m', inputs: {}, allowStrategy: false });
    report[name] = {
      ok: true,
      plots: (r.plots || []).map((p) => `${p.title}:${(p.points || []).length}`),
      fills: (r.fills || []).length,
      drawings: r.drawings ? Object.fromEntries(Object.entries(r.drawings).map(([k, v]) => [k, (v || []).length])) : null,
      warnings: r.warnings || null,
    };
  } catch (e) {
    report[name] = { ok: false, error: String(e.message || e).slice(0, 300) };
  }
}
fs.writeFileSync(path.join(dir, 'engine_probe.json'), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
