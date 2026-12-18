import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');
const mk = (spec) => spec.map(([o,h,l,c],i)=>({time:(i+1)*1000,open:o,high:h,low:l,close:c,volume:1}));
const r = await evaluatePine({ source: readFileSync('probe/probe-rearm.pine','utf8'),
  bars: mk([[100,101,99,100],[100,101,99,100],[100,101,99,100],[100,101,94,96],[96,101,96,100]]),
  symbol:'PROBE', timeframe:'1D', allowStrategy:true });
console.log('rearm', JSON.stringify((r.strategy?.trades??[]).map(x=>({eb:x.entryBar,xb:x.exitBar,ep:x.entryPrice,xp:x.exitPrice,profit:x.profit}))), 'open', (r.strategy?.open??[]).length, r.error??'');
