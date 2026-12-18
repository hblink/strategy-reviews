import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const mk = (spec) => spec.map(([o,h,l,c],i)=>({time:(i+1)*1000,open:o,high:h,low:l,close:c,volume:1}));
const src = readFileSync('probe/probe-timing.pine','utf8');
const run = async (bars, inputs, label) => {
  const r = await evaluatePine({ source: src, bars, symbol:'PROBE', timeframe:'1D', allowStrategy:true, inputs });
  console.log(label, '|', JSON.stringify((r.strategy?.trades??[]).map(x=>({eb:x.entryBar,xb:x.exitBar,xp:x.exitPrice}))), '| open', (r.strategy?.open??[]).length, r.error??'');
};
// bars: b0, b1 (signal), b2 (fill, open 100), b3, b4
const b2low = (v) => [[100,101,99,100],[100,101,99,100],[100,101,v,97],[97,101,95,96],[96,101,96,100]];
await run(mk(b2low(95)), {},  'X: exit 96 on fill bar (b2 low 95)        ');
await run(mk(b2low(97)), {},  'Y: exit 96 on fill bar, b2 ok, b3 low 95  ');
const flat3 = [[100,101,99,100],[100,101,99,100],[100,101,97,98],[97,101,95,96],[96,101,96,100]];
await run(mk(flat3), {},      'Y2: b2 no breach (97), b3 low 95          ');
await run(mk(flat3), {stopOnFillBar: 96, stopLater: 90}, 'Z: exit 96 on fill, 90 later, b3 low 95  ');
// was the later level ever applied? breach only later level: b2 ok, b3 low 92, b4 low 89
const deep = [[100,101,99,100],[100,101,99,100],[100,101,97,98],[97,101,92,93],[93,101,89,90]];
await run(mk(deep), {stopOnFillBar: 96, stopLater: 90},  'W: b3 low 92 (only 90 should hold), b4 89');
