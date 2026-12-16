// Run the recovered Volume Order Blocks source through the MarketView Pine engine
// and report exactly what the engine accepts, plots or rejects.
import fs from 'node:fs';
import path from 'node:path';
import { evaluatePine, renderPinePng } from '/home/ubuntu/marketview-terminal/server/pine.mjs';

const dir = path.dirname(new URL(import.meta.url).pathname);
const source = fs.readFileSync(path.join(dir, 'source.pine'), 'utf8');
const bars = JSON.parse(fs.readFileSync('/tmp/es5m.json', 'utf8'));

const out = { engine: 'marketview-terminal/server/pine.mjs', bars: bars.length, attempts: [] };

async function attempt(label, src) {
  const started = Date.now();
  try {
    const result = await evaluatePine({
      source: src,
      bars,
      symbol: 'ES',
      timeframe: '5m',
      inputs: {},
      allowStrategy: false,
    });
    out.attempts.push({
      label,
      ok: true,
      ms: Date.now() - started,
      plots: (result.plots || []).map((p) => ({ title: p.title, points: (p.points || []).length })),
      fills: (result.fills || []).length,
      lines: (result.lines || []).length,
      boxes: (result.boxes || []).length,
      labels: (result.labels || []).length,
      linefills: (result.linefills || []).length,
      fillColours: [...new Set((result.fills || []).flatMap((f) => (f.points || []).map((pt) => pt.color)))].slice(0, 4),
      warnings: result.warnings || null,
    });
    if (label === 'original') {
      try {
        const png = renderPinePng(result, bars, { title: 'Volume Order Blocks [BigBeluga] — ES 5m' });
        fs.writeFileSync(path.join(dir, 'engine-original.png'), png);
        out.attempts[out.attempts.length - 1].png = 'engine-original.png';
      } catch (e) {
        out.attempts[out.attempts.length - 1].renderError = String(e.message || e);
      }
    }
    return result;
  } catch (e) {
    out.attempts.push({ label, ok: false, ms: Date.now() - started, error: String(e.message || e).slice(0, 800) });
    return null;
  }
}

await attempt('original', source);
fs.writeFileSync(path.join(dir, 'engine_run.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
