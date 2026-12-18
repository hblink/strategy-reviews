import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const mk = (spec) => spec.map(([o,h,l,c],i)=>({time:(i+1)*1000,open:o,high:h,low:l,close:c,volume:1}));
const src = readFileSync('probe/probe-replace2.pine','utf8');
const run = async (bars, inputs, label) => {
  const r = await evaluatePine({ source: src, bars, symbol:'GC=F', timeframe:'1h', allowStrategy:true, inputs });
  console.log(label, '|', JSON.stringify((r.strategy?.trades??[]).map(x=>({eb:x.entryBar,xb:x.exitBar,ep:x.entryPrice,xp:x.exitPrice}))), '| open', (r.strategy?.open??[]).length, r.error??'');
};
// b0, b1 signal, b2 fill(open100, low 98), b3 low 96.5, b4
const bars = (b2l, b3l) => [[100,101,99,100],[100,101,99,100],[100,101,b2l,99],[99,101,b3l,97],[97,101,97,98]];
await run(mk(bars(98, 96.5)), {stopLvl: 98, lossTicks: 300}, 'A: tight stop 98 from bar3, b3 low 96.5 (loss=97)');
await run(mk(bars(98, 96.5)), {stopLvl: 96, lossTicks: 300}, 'B: loose stop 96 from bar3, b3 low 96.5 (loss=97)');
await run(mk(bars(96.5, 96)), {stopLvl: 96, lossTicks: 300}, 'C: fill-bar breach (b2 low 96.5 < 97)          ');
await run(mk(bars(98, 96.5)), {stopLvl: 98, lossTicks: 300, rearmFrom: 2}, 'D: re-arm from the fill bar (bar 2)        ');
