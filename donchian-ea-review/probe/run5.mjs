import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const mk = (spec) => spec.map(([o,h,l,c],i)=>({time:(i+1)*1000,open:o,high:h,low:l,close:c,volume:1}));
const run = async (bars, label) => {
  const r = await evaluatePine({ source: readFileSync('probe/probe-attached.pine','utf8'), bars, symbol:'PROBE', timeframe:'1D', allowStrategy:true });
  console.log(label, JSON.stringify((r.strategy?.trades??[]).map(x=>({eb:x.entryBar,xb:x.exitBar,ep:x.entryPrice,xp:x.exitPrice,profit:x.profit}))), 'open', (r.strategy?.open??[]).length, r.error??'');
};
await run(mk([[100,101,99,100],[100,101,99,100],[100,101,99,100],[100,101,94,96],[96,101,96,100]]), 'fill bar breach (bar3 low 94 < 96):');
await run(mk([[100,101,99,100],[100,101,99,100],[100,101,99,100],[100,101,97,100],[100,101,94,96],[96,101,96,100]]), 'breach one bar later:      ');
await run(mk([[100,101,99,100],[100,101,99,100],[100,101,99,100],[100,101,97,100],[97,101,97,100]]), 'no breach:                 ');
