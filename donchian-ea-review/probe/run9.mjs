import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const mk = (spec) => spec.map(([o,h,l,c],i)=>({time:(i+1)*1000,open:o,high:h,low:l,close:c,volume:1}));
const run = async (bars, label) => {
  const r = await evaluatePine({ source: readFileSync('probe/probe-replace.pine','utf8'), bars, symbol:'GC=F', timeframe:'1h', allowStrategy:true });
  console.log(label, r.ok, r.error??'', JSON.stringify((r.strategy?.trades??[]).map(x=>({eb:x.entryBar,xb:x.exitBar,ep:x.entryPrice,xp:x.exitPrice,size:x.size,profit:x.profit,comm:x.commission}))), 'open', (r.strategy?.open??[]).length);
};
// fill bar 3 (open 100); loss 300 ticks = 3.0 -> stop 97. On bar 3 re-arm stop = 94.
// low 96.5 breaches only 97.
await run(mk([[100,101,99,100],[100,101,99,100],[100,101,99,100],[100,101,96.5,97],[97,99,96,98]]), 'A: bar3 low 96.5 (only the loss leg 97 breached):');
// low 95 breaches 97 but not 94
await run(mk([[100,101,99,100],[100,101,99,100],[100,101,99,100],[100,101,95,97],[97,99,95,98]]), 'B: bar3 low 95 (97 and 94 breach? no, 94 not):     ');
// low 93 breaches both 97 and 94; which price?
await run(mk([[100,101,99,100],[100,101,99,100],[100,101,99,100],[100,101,93,97],[97,99,93,98]]), 'C: bar3 low 93 (both breach):                       ');
