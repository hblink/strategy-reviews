import { readFileSync, writeFileSync } from 'node:fs';
import { evaluatePine, renderPinePng } from '/home/ubuntu/marketview-terminal/server/pine.mjs';
const [file, barsFile, ledgerOut, pngOut, inputsJson] = process.argv.slice(2);
const source = readFileSync(file, 'utf8');
const bars = JSON.parse(readFileSync(barsFile, 'utf8'));
const inputs = inputsJson ? JSON.parse(inputsJson) : {};
const res = await evaluatePine({ source, bars, symbol: 'QQQ', timeframe: '1H', allowStrategy: true, inputs });
writeFileSync(ledgerOut, JSON.stringify({ ok: res.ok, error: res.error ?? null, bars: bars.length, trades: res.strategy?.trades ?? [], stats: res.strategy?.stats ?? null }));
if (res.ok) { const png = renderPinePng(res, bars, { width: 1600, height: 780 }); writeFileSync(pngOut, png); }
console.log(JSON.stringify({ ok: res.ok, error: res.error ?? null, trades: (res.strategy?.trades ?? []).length, stats: res.strategy?.stats ?? null }));
