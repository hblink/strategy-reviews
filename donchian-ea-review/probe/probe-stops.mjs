import { readFileSync } from 'node:fs';
const { evaluatePine } = await import('/home/papa/marketview-terminal/server/pine.mjs');

const mk = (spec) => spec.map(([o,h,l,c],i)=>({time:(i+1)*1000,open:o,high:h,low:l,close:c,volume:1}));
const run = async (source, bars, label) => {
  const r = await evaluatePine({ source, bars, symbol:'PROBE', timeframe:'1D', allowStrategy:true });
  const t = r.strategy?.trades ?? [];
  console.log(label, '| ok', r.ok, r.error ?? '', '| trades', JSON.stringify(t.map(x=>({eb:x.entryBar,xb:x.exitBar,ep:x.entryPrice,xp:x.exitPrice,profit:x.profit}))), '| open', (r.strategy?.open??[]).length);
};

const S = `//@version=6
strategy("probe", overlay=true, initial_capital=10000, margin_long=1, margin_short=1, default_qty_type=strategy.fixed, default_qty_value=1)
if bar_index == 1
    strategy.entry("L", strategy.long)
if strategy.position_size > 0 and barstate.isconfirmed
    strategy.exit("XL", "L", stop = 95)
`;

// A: fill bar = index 2 (open 100). Bar 2 low 94 breaches 95 -> should exit bar 2 @95
await run(S, mk([[100,101,99,100],[100,101,99,100],[100,101,94,96],[96,101,96,100]]), 'A breach on fill bar  ');
// B: no breach on fill bar, breach on next bar
await run(S, mk([[100,101,99,100],[100,101,99,100],[100,101,96,100],[100,101,94,96],[96,101,96,100]]), 'B breach one bar later');
// C: never breaches at all (bars all above 95)
await run(S, mk([[100,101,99,100],[100,101,99,100],[100,101,96,100],[100,101,97,100],[100,101,96,100]]), 'C never breaches    ');
// D: gap through: bar opens 90 after fill
await run(S, mk([[100,101,99,100],[100,101,99,100],[100,101,96,100],[90,92,89,91],[91,101,91,100]]), 'D gap through       ');
