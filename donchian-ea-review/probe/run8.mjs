import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const mk = (spec) => spec.map(([o,h,l,c],i)=>({time:(i+1)*1000,open:o,high:h,low:l,close:c,volume:1}));
const bars = mk([[100,101,99,100],[100,101,99,100],[100,101,99,100],[100,101,94,96],[96,101,96,100],[96,101,92,94],[94,101,94,100]]);
const r = await evaluatePine({ source: readFileSync('probe/probe-loss.pine','utf8'), bars, symbol:'GC=F', timeframe:'1h', allowStrategy:true });
console.log('ok', r.ok, r.error ?? '');
console.log('trades', JSON.stringify(r.strategy?.trades ?? []));
const mt = r.plots.find(p=>p.title==='mintick');
console.log('mintick', mt?.points?.map(p=>p.value));
for (const t of ['avg']) { const p = r.plots.find(x=>x.title===t); console.log(t, p?.points?.map(q=>q.value)); }
