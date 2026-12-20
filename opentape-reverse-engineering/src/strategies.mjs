import {verify,stamp,periods} from './history.mjs'
import {mean,sd} from './model.mjs'

export const bots=[
  {id:'meridian',name:'Meridian',symbol:'BTC',type:'Momentum',color:'#77b9ff',
    summary:'Catch a six-day move when it outpaces recent volatility.',
    rules:'Compute M = ln(C[t] / C[t−6]) / (sqrt(6) × population SD of the last 24 daily log returns). Skip entry when dispersion is zero. Enter if M > 1 and close > SMA50. Exit when M ≤ 0, dispersion is zero or close < SMA50.',
    inspect:'Plot M with 0 and +1 levels. Log the six-day return and the volatility denominator separately. Verify a constant price series stays flat and that M exactly 1 cannot enter.',
    signal:s=>[s.mom>1 && s.c>s.avg(50),s.mom<=0||s.c<s.avg(50)]},
  {id:'channel',name:'Horizon',symbol:'ETH',type:'Channel breakout',color:'#ad99ff',
    summary:'Follow a new 55-day high until shorter support breaks.',
    rules:'Enter if close > the maximum high of the previous 55 bars. Exit if close < the minimum low of the previous 20 bars. Exclude the current bar from both channels. A wick or a close equal to the boundary is insufficient.',
    inspect:'Show the 55/20 channel and timestamp the bar setting each boundary. Verify a wick above resistance with a close inside the range causes no trade, then check that the old extreme expires on schedule.',
    signal:s=>[s.c>s.top(55),s.c<s.floor(20)]},
  {id:'nightweave',name:'Nightweave',symbol:'SOL',type:'Mean reversion',color:'#6ae2cb',
    summary:'Look for an oversold close within a longer uptrend.',
    rules:'Use SMA20 and the population SD of the last 20 closes including today. Enter if close < SMA20 − 2 × SD and close > SMA100. Exit on close ≥ SMA20 or at 10 bars held, whichever comes first. Count the fill day as bar one.',
    inspect:'Show the lower band, mean, z-score and time remaining. Verify a decline below SMA100 blocks a new entry. Test a position that stays below its mean through the tenth close and exits on the following open.',
    signal:(s,held)=>[s.c<s.avg(20)-2*s.vol20 && s.c>s.avg(100),s.c>=s.avg(20)||held>=10]},
  {id:'orbit',name:'Orbit',symbol:'BTC',type:'Trend following',color:'#ffc980',
    summary:'Stay invested while the fast average leads the slow one.',
    rules:'Enter when SMA20 > SMA100. Exit when SMA20 ≤ SMA100. Use simple equally weighted means of completed closing prices including the current close. Evaluate the state every evening, including at startup. Do not require a fresh crossover.',
    inspect:'Plot both averages with the spread in basis points. Test a restart during an established trend, equal averages and a cross followed by a gap down at the next open.',
    signal:s=>[s.avg(20)>s.avg(100),s.avg(20)<=s.avg(100)]},
  {id:'pulse',name:'Pulse',symbol:'XRP',type:'Volume breakout',color:'#f895b7',
    summary:'Filter a 20-day breakout for unusually high trading volume.',
    rules:'Enter if close > the previous 20 highs and today’s base volume > 1.5 × the mean base volume of the previous 20 bars. Exclude today from both reference windows. Exit if close < SMA10 or after 20 bars held including the fill day.',
    inspect:'Show the volume multiple and breakout level. Store rejected breakouts and their exact volume. Test a volume spike without a breakout and a breakout with volume exactly at the threshold.',
    signal:(s,held)=>[s.c>s.top(20)&&s.volume>1.5*s.baseVolume,s.c<s.avg(10)||held>=20]},
  {id:'vector',name:'Vector',symbol:'ETH',type:'Pullback',color:'#82d7ff',
    summary:'Wait for price to reclaim its short average in a rising trend.',
    rules:'Enter when SMA20 > SMA100, yesterday’s close ≤ yesterday’s SMA10 and today’s close > today’s SMA10. Exit on close < SMA20 or SMA20 ≤ SMA100. Use each day’s own trailing window including that day.',
    inspect:'Mark the failed and successful retests of SMA10 and show both dated averages. Verify that two consecutive closes above SMA10 cannot trigger entry, then test a reclaim while SMA20 is below SMA100.',
    signal:s=>[s.avg(20)>s.avg(100)&&s.prev<=s.avg(10,1)&&s.c>s.avg(10),s.c<s.avg(20)||s.avg(20)<=s.avg(100)]}
]
export const byId=id=>bots.find(b=>b.id===id)
export const defaults={capital:10000,days:1095,fee:10,exitMode:'scale',allocation:50,stop:8,slippage:5,target:5,trim:75}
export const ranges={capital:[100,1000000],fee:[0,200],allocation:[1,100],stop:[1,50],slippage:[0,200],target:[1,100],trim:[1,99]}
export const exits={scale:'Partial exit',classic:'Full exit'}
export function exitRule({exitMode,trim,target}){
  if(exitMode==='classic')return 'Hold all units until the normal exit. Do not take partial profits.'
  return `After entry, sell ${trim}% of the original units once if a daily high strictly exceeds ${100+target}% of the entry fill price. Use the ${100+target}% level less sell slippage and fees. Keep the last ${100-trim}% until the normal exit. A pending full exit at the open takes priority.`
}
export function settings(options={}){
  const config=Object.fromEntries(Object.entries(defaults).map(([key,value])=>[key,options[key]===undefined?value:options[key]]))
  for(const [key,[min,max]] of Object.entries(ranges)){
    if(!Number.isInteger(config[key])||config[key]<min||config[key]>max)throw Error(`${key} must be ${min}–${max}`)
  }
  if(!periods.includes(config.days))throw Error('Choose '+periods.join(', ')+' days')
  if(typeof config.exitMode!=='string'||!Object.hasOwn(exits,config.exitMode))throw Error('Unknown exit mode')
  return config
}
export function features(rows,i){
  if(i<99||i>=rows.length)throw Error('Need 100 completed candles')
  const closes=rows.slice(i-99,i+1).map(r=>r[4])
  const c=closes.at(-1)
  const logWindow=closes.slice(-25)
  const vol=sd(logWindow.slice(1).map((p,j)=>Math.log(p/logWindow[j])))
  return {
    c,prev:closes.at(-2),volume:rows[i][5],baseVolume:mean(rows.slice(i-20,i).map(r=>r[5])),
    avg:(n,lag=0)=>mean(closes.slice(100-lag-n,100-lag)),
    top:n=>Math.max(...rows.slice(i-n,i).map(r=>r[2])),
    floor:n=>Math.min(...rows.slice(i-n,i).map(r=>r[3])),
    vol20:sd(closes.slice(-20)),mom:vol>0?Math.log(c/closes.at(-7))/(Math.sqrt(6)*vol):0
  }
}

// Decide on yesterday's completed candle, transact at today's open. Equity is
// marked at each close. Final liquidation is for the comparison only.
export function backtest(rows,id,options={}){
  const bot=byId(id)
  if(!bot)throw Error('Unknown bot')
  const config=settings(options)
  const {capital,days,fee,exitMode,slippage,allocation,stop:loss,target,trim}=config
  const fraction=trim/100
  verify(rows)
  if(rows.length<days+100)throw Error('Insufficient warm-up data')
  const start=rows.length-days, rate=fee/10000, slip=slippage/10000
  let cash=capital, position=null, peak=capital, drawdown=0, costs=0, exposed=0
  const trades=[],curve=[capital]
  const buy=open=>open*(1+slip)*(1+rate)
  const sell=open=>open*(1-slip)*(1-rate)
  function sellUnits(units,ref){
    const proceeds=units*sell(ref)
    costs+=units*ref-proceeds
    cash+=proceeds
    return proceeds
  }
  function close(t,ref,reason){
    const {units,remaining,budget,paid,partialDate,partialPrice,...entry}=position
    const proceeds=paid+sellUnits(remaining,ref)
    const finalPrice=ref*(1-slip)
    const priceOut=partialDate ? fraction*partialPrice+(1-fraction)*finalPrice : finalPrice
    trades.push({...entry,units,partialDate,partialPrice,exit:stamp(t),finalPrice,priceOut,profit:proceeds-budget,reason})
    position=null
  }
  for(let i=start;i<rows.length;i++){
    const [t,open,high,,last]=rows[i]
    const s=features(rows,i-1)
    const [enter,exit]=bot.signal(s,position?i-position.index:0)
    if(position){
      const stop=s.c<=position.priceIn*(1-loss/100)
      if(stop||exit)close(t,open,stop?'close stop':'signal')
    } else if(enter) {
      const budget=cash*(allocation/100), units=budget/buy(open)
      costs+=budget-units*open
      cash-=budget
      position={index:i,entry:stamp(t),priceIn:open*(1+slip),units,budget,remaining:units,paid:0,partialDate:null,partialPrice:null}
    }
    // A standing trigger can fire on the entry day. Never re-use its proceeds
    // before the last units exit. A partial sale does not create a second win.
    if(exitMode==='scale'&&position&&!position.partialDate&&high>position.priceIn*(1+target/100)){
      const ref=position.priceIn*(1+target/100)
      position.paid=sellUnits(position.units*fraction,ref)
      position.remaining=position.units*(1-fraction)
      position.partialDate=stamp(t)
      position.partialPrice=ref*(1-slip)
    }
    if(position)exposed++
    if(i===rows.length-1&&position)close(t,last,'end of window')
    const equity=cash+(position?.remaining||0)*last
    peak=Math.max(peak,equity)
    drawdown=Math.max(drawdown,1-equity/peak)
    curve.push(equity)
  }
  const win=trades.filter(t=>t.profit>0).length
  const best=trades.reduce((top,t)=>!top||t.profit>top.profit?t:top,null)
  const attribution=best?{best:best.profit,exit:best.exit,other:cash-capital-best.profit}:null
  return {id,...config,from:stamp(rows[start][0]),to:stamp(rows.at(-1)[0]),
    profit:cash-capital,net:cash/capital-1,drawdown,costs,win,trades,curve,exposed,attribution,
    hold:sell(rows.at(-1)[4])/buy(rows[start][1])-1}
}
