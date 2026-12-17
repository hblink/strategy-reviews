import { readFileSync, writeFileSync } from "node:fs";
import { evaluatePine } from "/home/ubuntu/marketview-terminal/server/pine.mjs";
const source = readFileSync("stochrsi-range.pine", "utf8");
const bars = JSON.parse(readFileSync("bars-usdjpy-1h-20k.json", "utf8"));
const res = await evaluatePine({ source, bars, symbol: "USDJPY", timeframe: "1h", allowStrategy: false });
if (!res.ok) { console.error("refused:", res.error); process.exit(1); }
const get = (k) => res.plots.find(p => p.key === k).points;
const out = {};
for (const k of ["sigLong", "sigShort", "inRange", "kRaw", "dRaw"]) {
  const pts = get(k);
  out[k] = pts.map(p => p.value);
  out[k + "_times"] = pts.map(p => p.time);
}
writeFileSync("pine-signals.json", JSON.stringify(out));
const count = (a) => a.filter(v => Number(v) === 1).length;
console.log("pine long", count(out.sigLong), "short", count(out.sigShort), "inRange bars", count(out.inRange));
