import {history,coins,DAY,midnight,stamp,venue,availableDays} from './history.mjs'
import {prediction} from './releases.mjs'
import {horizons} from './model.mjs'
import {backtest,bots,byId,defaults,settings,exitRule,ranges} from './strategies.mjs'
import {promptFor} from './prompts.mjs'
import {projection,equityGraph,pct,usd,money,direction} from './charts.mjs'

const labels=['1D','1W','1M','3M','1Y']
const logo=s=>['BTC','ETH','SOL','XRP'].includes(s)?window.TAPE.logo(s):`<img class="token token-${s}" width="24" height="24" src="assets/coins/${s}.png" alt="">`
const dateLabel=d=>new Date(d+'T00:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',day:'numeric',month:'short',year:'numeric'})
const cache=new Map()
let observer
async function load(symbol){
  const key=symbol+midnight()
  if(!cache.has(key))cache.set(key,history(symbol).catch(error=>{cache.delete(key);throw error}))
  const bars=await cache.get(key)
  if(bars.at(-1)[0]+DAY<midnight())cache.delete(key)
  return bars
}
const colored=(v,format=pct)=>`<span class="${direction(v)}">${format(v)}</span>`
const stat=(label,value)=>`<div><dt>${label}</dt><dd>${value}</dd></div>`
const seg=(href,text,selected)=>`<a href="${href}" ${selected?'aria-current="true"':''}>${text}</a>`
const stale=day=>day<stamp(midnight()-DAY)?`<div class="stale" role="status">Last available data through ${day} UTC. <button data-retry>Refresh</button></div>`:''
const connect=icon=>`<button data-connect class="secondary">${icon('terminal')}Connect MCP</button>`
const head=(title,description,actions)=>`<div class="lab-head"><div><h1>${title}</h1><p>${description}</p></div>${actions}</div>`
const link=(bot='',config={},symbol='')=>{
  const args=new URLSearchParams()
  if(symbol)args.set('symbol',symbol)
  for(const k of Object.keys(defaults))if(config[k]!=null&&config[k]!==defaults[k])args.set(k,config[k])
  return '#bots'+(bot?'/'+bot:'')+(args.size?'?'+args:'')
}
function reportView(symbol,h,o,icon){
  const name=coins[symbol],{low,mid,high}=o.path.at(-1), v=o.validation
  const trend=mid/o.price-1
  const route=(s,n,width=o.band)=>'#outlook/'+s+'/'+n+(width===80?'?band=80':'')
  const asset=s=>seg(route(s,h),logo(s)+s,symbol===s)
  const period=(n,i)=>seg(route(symbol,n),labels[i],h===n)
  const limits=h===365?'A few market cycles can dominate the annual results.':'Overlapping historical matches may reflect the same move.'
  const verdict=v.windows<5?'Too few periods for a reliable comparison.':v.mae>v.flat?'The unchanged-price baseline had a smaller error.':'The model matched or improved on the unchanged-price baseline.'
  const src=venue(symbol), info=o.indicators
  const reason=info.cycle!=null?`The same year of the previous four-year cycle moved ${pct(info.cycle)}. The target limits that move using Bitcoin’s trailing volatility.`:
    h===365?`The 200-day mean is ${money(info.mean200)}. The target combines a partial return toward it with volatility-adjusted historical moves.`:
    h===90?`The target combines the past month’s ${pct(o.month)} move, the 200-day mean and similar price patterns.`:
    `${name} moved ${pct(o.week)} this week and ${pct(o.month)} over 30 days. Similar periods had a volatility-adjusted median move of ${pct(info.matched)}.`
  const symbols=Object.keys(coins)
  const quick=symbols.slice(0,8)
  if(!quick.includes(symbol))quick[7]=symbol
  const recent=o.previous.map(p=>`<tr><td>${p.release}</td><td>${p.target}</td><td>${money(p.price)}</td><td>${p.actual==null?'Pending':money(p.actual)}</td></tr>`).join('')
  const next=o.next<=stamp(midnight())?'Waiting for data':dateLabel(o.next)
  return `
    ${head('AI Outlook','Price targets and historical ranges for '+symbols.length+' crypto markets.',`<button class="secondary market-open" type="button" aria-haspopup="dialog">${icon('search')} All ${symbols.length} markets</button>`)}
    <dialog id="marketsList" aria-label="Choose market">
      <div class="dialogtop"><h2>Choose market</h2><button type="button" data-close aria-label="Close markets">${icon('close')}</button></div>
      <input type="search" aria-label="Search markets" placeholder="Search coin or ticker" autocomplete="off">
      <div class="market-choices">${symbols.map(k=>seg(route(k,h),logo(k)+`<span>${k}<small>${coins[k]}</small></span>`,k===symbol)).join('')}</div>
      <p hidden>No matching markets</p>
    </dialog>
    <div class="switch coins">${quick.map(asset).join('')}</div>
    ${stale(o.latestDay)}
    <div class="forecast">
      <section class="panel graph-panel">
        <div class="spread">
          <div class="asset">${logo(symbol)}<div>${name}<small>${symbol} / ${src.quote}</small></div></div>
          <div class="switch">${horizons.map(period).join('')}</div>
        </div>
        <div class="big-value">${money(o.price)} <small>${src.name} · ${o.asOf} UTC</small></div>
        <div id="projection" tabindex="0" aria-label="Price chart. Use left and right arrows to inspect dates."></div>
        <div class="spread band-row"><div class="legend"><span>Close</span><span>Target</span><span>Range</span></div>
        <div class="switch" aria-label="Model range">${[50,80].map(v=>seg(route(symbol,h,v),v+'%',o.band===v)).join('')}</div></div>
      </section>
      <section class="panel forecast-info">
        <div class="lab-tag">${icon('orbit')} ${h}-day outlook <span class="bias ${direction(trend)}">${o.observed!==null?'Closed':trend>.0005?'Bullish':trend<-.0005?'Bearish':'Neutral'}</span></div>
        <div class="muted">Price target · ${dateLabel(o.target)}</div>
        <div class="big-value">${money(mid)} ${colored(trend)}</div>
        <dl class="limits">${stat('Lower · P'+o.lower,money(low))}${stat('Upper · P'+o.upper,money(high))}</dl>
        <p>${o.observed!==null?`Closed at ${money(o.observed)} on ${o.target}. ${Math.abs(100*(o.observed/mid-1)).toFixed(2)}% away from the target.`:reason}</p>
        <div class="upbar"><div style="width:${100*o.up/o.count}%"></div></div>
        <div class="spread ratios"><span>${o.up} of ${o.count} matches higher</span><span>${o.count-o.up} flat or lower</span></div>
        <a class="secondary" href="${link('',{},symbol)}">${icon('bot')} Explore ${symbol} bot prompts →</a>
      </section>
    </div>
    <div class="delivery">
      <span>${logo(symbol)} ${symbol} · Last prediction <strong>${dateLabel(o.published)}</strong></span>
      <span>Next update <strong>${next}</strong></span>
    </div>
    <section class="panel validation">
      <div><h2>Model check</h2><p>${verdict} ${limits}</p></div>
      <dl>${stat('Inside range',v.windows?v.inside+' / '+v.windows:'—')}${stat('Model error',v.windows?(v.mae*100).toFixed(2)+' pp':'—')}${stat('Flat price error',v.windows?(v.flat*100).toFixed(2)+' pp':'—')}</dl>
    </section>
    <details class="panel methodology">
      <summary>${symbol} prediction history · ${labels[horizons.indexOf(h)]}</summary>
      <p>New forecasts use completed UTC candles. Updates arrive daily for the first seven days, then weekly. A published target stays fixed until the next release.</p>
      <div class="recent-table"><table><thead><tr><th>Released UTC</th><th>Target date</th><th>Target</th><th>Actual close</th></tr></thead><tbody>${recent}</tbody></table></div>
    </details>
    <details class="panel methodology">
      <summary>How the model works</summary>
      <p>OpenTape fits a k-nearest neighbors model to ${o.rows.toLocaleString('en-US')} closed daily candles from <a target="_blank" rel="noopener" href="${src.docs}">${src.name} ↗</a>, starting ${o.from}. It compares volatility-scaled 1, 7, 30 and 90-day returns, 30-day volatility and distance from the 60-day closing high.</p>
      <p>Each match needs a complete ${h}-day outcome. ${info.cycle!==null?'The annual BTC target takes the one-year log return starting 1,460 days earlier and caps its magnitude at one annualized standard deviation measured over the preceding four years. The cycle series starts in December 2015.':'Targets through 30 days shrink the volatility-adjusted median toward zero. Longer targets use the 200-day mean and historical moves, with a recent momentum term at 90 days.'} Annual ranges blend matched moves with trailing volatility. The bounds are model scenarios and the target is an estimate. The higher / lower counts use the original matches.</p>
      <p>50% shows the central scenario. Use 80% to include more extreme outcomes. Inside range counts actual closes between the chosen bounds in past tests. Neither setting guarantees future coverage.</p>
      <p>Each test uses only information available at the starting close. Errors measure average absolute differences in percentage points of return over up to 90 daily, 52 weekly or 24 longer non-overlapping periods. A dash indicates insufficient data. ${v.windows?'The previous model had '+(v.prior*100).toFixed(2)+' pp error on the same '+v.windows+' periods.':''}</p>
      <h3>Closest starting dates and subsequent ${h}-day returns</h3>
      <div class="matches">${o.nearest.map(n=>`<span>${n.date} ${colored(n.change)}</span>`).join('')}</div>
    </details>`
}
function botTitle(bot,symbol){
  return `<div class="bot-title"><img src="assets/bots/${bot.id}.webp" alt="" width="1280" height="458">
  <div><h2>${bot.name}</h2><span>${bot.type}</span></div><div class="coin">${logo(symbol)}${symbol}</div></div>`
}
const metrics=r=>`<dl class="stats">${stat('Trades',r.trades.length)}${stat('Win rate',r.trades.length?pct(r.win/r.trades.length,false):'—')}${stat('Max drawdown',pct(-r.drawdown))}</dl>`
const total=r=>`<div class="pnl"><small>Backtest P&amp;L</small><div>${colored(r.profit,usd)} ${colored(r.net)}</div></div>`
const copy=(bot,icon)=>`<button class="primary" data-prompt="${bot.id}">${icon('copy')}Copy prompt</button>`
function card(bot,symbol,r,icon,filter){
  const url=link(bot.id,r,filter)
  return `<article class="panel strategy">
    <a href="${url}">${botTitle(bot,symbol)}
    <p>${bot.summary}</p>
    ${total(r)}
    ${equityGraph(r)}
    ${metrics(r)}</a>
    <div class="buttons"><a href="${url}" class="secondary">View strategy</a>${copy(bot,icon)}</div>
  </article>`
}
function controls(config,filter,bot,periods,expanded){
  const options=(values,current)=>values.map(([v,t])=>`<option value="${v}" ${v===current?'selected':''}>${t}</option>`).join('')
  const field=(name,label)=>`<label>${label}<input type="number" min="${ranges[name][0]}" max="${ranges[name][1]}" required name="${name}" step="1" value="${config[name]}"></label>`
  const periodName={30:'30 days',90:'90 days',180:'180 days',365:'1 year',730:'2 years',1095:'3 years'}
  const quote=venue(filter||bot?.symbol||'BTC').quote
  return `<form id="tuning">
    <label>Market<select name="symbol">${options([['',bot?'Default · '+bot.symbol:'Bot defaults'],...Object.keys(coins).map(k=>[k,k+' / '+venue(k).quote])],filter)}</select></label>
    <label>Period<select name="days">${options(periods.map(n=>[n,periodName[n]]),config.days)}</select></label>
    <label>Exit rule<select name="exitMode">${options([['scale','Partial exit'],['classic','Full exit']],config.exitMode)}</select></label>
    ${field('capital','Capital ('+quote+')')}${field('fee','Fee (bps)')}
    <button type="submit" class="secondary">Run backtest</button>
    <details class="risk-controls" ${expanded?'open':''}>
      <summary>Risk & execution <span>${config.allocation}% size · ${config.stop}% stop · ${config.slippage} bps slippage${config.exitMode==='scale'?' · '+config.trim+'% off at +'+config.target+'%':''}</span></summary>
      <div class="risk-grid">
        ${field('allocation','Position size (%)')}${field('stop','Stop at close (%)')}${field('slippage','Slippage (bps)')}
        ${config.exitMode==='scale'?field('target','Profit trigger (%)')+field('trim','Sell at trigger (%)'):''}
        <a class="reset-risk" href="${link(bot?.id,{days:config.days,fee:config.fee,capital:config.capital,exitMode:config.exitMode},filter)}">Reset risk</a>
      </div>
    </details>
  </form>`
}
function botView(bot,symbol,r,icon,alt){
  const a=r.attribution
  const sub=`<div class="panel strategy deep">${botTitle(bot,symbol)}
    ${total(r)}${equityGraph(r)}
    ${metrics(r)}
    <dl class="stats">${stat('Buy & hold',colored(r.hold))}${stat('Total costs',money(r.costs,2))}${stat('Days invested',r.exposed)}</dl>
    ${a?`<div class="contribution"><div class="spread">Best trade · ${a.exit} ${colored(a.best,usd)}</div>
    <div class="spread">Other ${r.trades.length-1} trades ${colored(a.other,usd)}</div></div>`:''}
    <h3>Signal rules</h3><p>${bot.rules}</p>
    <p>${exitRule(r)}</p>
    <p>${alt.exitMode==='classic'?'Full exit':'Partial exit at +'+r.target+'%'} on the same dates · ${colored(alt.profit,usd)} · ${alt.trades.length?pct(alt.win/alt.trades.length,false)+' win rate':'No trades'}</p>
    <p>Exit on a close ${r.stop}% below entry or worse. The next open can gap through the threshold.</p>
    <div class="buttons"><button class="secondary" data-csv>${icon('download')}Trades CSV</button>
    <a class="secondary" href="#outlook/${symbol}/7">${icon('orbit')}AI Outlook</a></div>
  </div>`
  return `<div class="build-layout">${sub}
    <section class="panel instructions"><div class="spread"><h2>Build prompt</h2>${copy(bot,icon)}</div>
      <p>Connect OpenTape MCP, then paste this into your coding agent.</p>
      <pre id="longPrompt" tabindex="0"></pre>
      <div class="buttons">${connect(icon)}<button class="secondary" data-file>${icon('download')}Save .md</button></div>
    </section></div>`
}

function save(name,content,type){
  const el=document.createElement('a')
  el.href=URL.createObjectURL(new Blob([content],{type}))
  el.download=name
  el.click()
  setTimeout(()=>URL.revokeObjectURL(el.href),5000)
}
function setupConnect(message){
  document.getElementById('agent').click()
  document.getElementById('prompt').textContent=message
}
export async function mount({root,mode,hash,icon,toast,active}){
  observer?.disconnect()
  root.onclick=null
  const [path,query]=hash.split('?')
  const [,key,days]=path.split('/')
  let example
  if(mode==='outlook'){
    const symbol=Object.hasOwn(coins,key)?key:'BTC', h=horizons.includes(+days)?+days:7
    const rows=await load(symbol)
    if(!active())return
    const o=prediction(rows,h,new URLSearchParams(query).get('band')==='80'?80:50,symbol)
    root.innerHTML=reportView(symbol,h,o,icon)
    const modal=root.querySelector('#marketsList'),search=modal.querySelector('input')
    root.querySelector('.market-open').onclick=()=>{modal.showModal();search.focus()}
    modal.onclick=e=>{
      if(e.target.closest('a'))modal.close()
      if(e.target===modal){
        const rect=modal.getBoundingClientRect()
        if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)modal.close()
      }
    }
    search.oninput=()=>{
      const term=search.value.toLowerCase().trim()
      let visible=0
      for(const a of modal.querySelectorAll('a')){
        a.hidden=!a.textContent.toLowerCase().includes(term)
        if(!a.hidden)visible++
      }
      modal.querySelector('p').hidden=visible!==0
    }
    search.onkeydown=e=>{if(e.key==='Enter')modal.querySelector('a:not([hidden])')?.click()}
    const graph=root.querySelector('#projection')
    const publishedRows=rows.filter(r=>stamp(r[0])<=o.asOf)
    observer=new ResizeObserver(()=>{if(active())projection(graph,publishedRows,o)})
    observer.observe(graph)
    example='Use market_outlook for '+symbol+' with horizon '+h+' and band '+o.band+'. Compare the estimate with the baseline and report both errors.'
  }else{
    const bot=byId(key),args=new URLSearchParams(query)
    const filter=Object.hasOwn(coins,args.get('symbol'))?args.get('symbol'):''
    const config=settings(Object.fromEntries(Object.keys(defaults).filter(k=>args.has(k)).map(k=>[k,k==='exitMode'?args.get(k):Number(args.get(k))])))
    const market=b=>filter||b.symbol
    const list=bot?[bot]:bots
    const names=[...new Set(list.map(market))]
    const histories=await Promise.all(names.map(load))
    if(!active())return
    const end=Math.min(...histories.map(rows=>rows.at(-1)[0]))
    const inputs=new Map(names.map((s,i)=>[s,histories[i].filter(r=>r[0]<=end)]))
    const supported=availableDays(Math.min(...Array.from(inputs.values(),r=>r.length)))
    const adjusted=!supported.includes(config.days)
    if(adjusted)config.days=supported.at(-1)
    const src=venue(market(list[0]))
    const reports=list.map(b=>backtest(inputs.get(market(b)),b.id,config))
    const r=reports[0]
    const main=bot?`<a class="back" href="${link('',config,filter)}">← All bot prompts</a>`:
      head('Bot Prompts','Choose a strategy, connect MCP and paste the prompt into your coding agent.',connect(icon))
    const alt=bot&&backtest(inputs.get(market(bot)),bot.id,{...config,exitMode:r.exitMode==='classic'?'scale':'classic'})
    const note=`<div class="run-note">${src.name} spot · ${r.from} to ${r.to} UTC · ${config.allocation}% allocation · ${config.exitMode==='scale'?config.trim+'% off at +'+config.target+'%':'Full exit'} · ${config.fee} bps fee + ${config.slippage} bps slippage per side${adjusted?' · Longest available period selected':''}</div>`
    const custom=['allocation','stop','slippage','trim','target'].some(k=>config[k]!==defaults[k])
    root.innerHTML=main+controls(config,filter,bot,supported,custom||args.get('risk')==='open')+stale(r.to)+note+
      (bot?botView(bot,market(bot),r,icon,alt):`<div class="cards">${list.map((b,i)=>card(b,market(b),reports[i],icon,filter)).join('')}</div>`)+
      `<details class="panel methodology"><summary>Backtest method and sources</summary>
      <p>${exitRule(r)} All fills for one position count as one trade. A win requires positive net profit after costs. The partial exit setting was chosen after comparing historical runs, so treat these results as in-sample.</p>
      <p>Each strategy starts with ${money(config.capital,0)} and holds at most one long spot position. Decisions use completed <a href="${src.docs}" target="_blank" rel="noopener">${src.name} daily candles ↗</a>. Fills use the following open. A ${config.stop}% close-based stop applies to every strategy. Positions still open at the end are sold at the last close for this comparison.</p>
      <p>The line tracks end-of-day equity. Drawdown measures the largest decline from a prior peak. Costs include fees and adverse slippage on each fill. Buy and hold uses the entire starting balance. A basis point is 0.01%. These are historical calculations, not account earnings.</p>
      <p>Further reading on <a href="https://link.springer.com/article/10.1007/s10479-019-03357-1" target="_blank" rel="noopener">technical rules in crypto ↗</a> and <a href="https://www.sciencedirect.com/science/article/abs/pii/S1544612319303770" target="_blank" rel="noopener">range breakouts ↗</a>. Inspect the <a href="https://github.com/nekt0/free-trading-apis/blob/main/lab/strategies.mjs" target="_blank" rel="noopener">exact OpenTape formulas ↗</a>.</p></details>`
    const build=b=>promptFor(b.id,market(b),config)
    if(bot)root.querySelector('#longPrompt').textContent=build(bot)
    const form=root.querySelector('#tuning')
    form.onsubmit=e=>{
      e.preventDefault()
      const params=Object.fromEntries(new FormData(form))
      const values=Object.fromEntries(Object.keys(defaults).map(k=>[k,k==='exitMode'?params[k]:Number(params[k]??config[k])]))
      let next=link(bot?.id,settings(values),params.symbol)
      if(form.querySelector('details').open)next+=(next.includes('?')?'&':'?')+'risk=open'
      if(location.hash===next)toast('Backtest is up to date')
      else location.hash=next
    }
    form.querySelector('.reset-risk').onclick=e=>{
      e.preventDefault()
      for(const name of ['allocation','stop','slippage','target','trim'])if(form.elements[name])form.elements[name].value=defaults[name]
      form.requestSubmit()
    }
    form.onchange=e=>{if(e.target.tagName==='SELECT')form.requestSubmit()}
    example='Run bot_backtest with '+JSON.stringify({id:r.id,symbol:market(list[0]),...config})+'. Compare net return, drawdown and buy-and-hold over the same dates.'
    root.onclick=async e=>{
      const el=e.target.closest('button')
      if(!el)return
      const d=el.dataset
      if(d.prompt){
        const b=byId(d.prompt),text=build(b)
        try{
          await navigator.clipboard.writeText(text)
          el.textContent='✓ Copied'
          setTimeout(()=>el.innerHTML=icon('copy')+'Copy prompt',1600)
        }catch{
          if(!bot)location.hash=link(b.id,config,filter)
          else window.getSelection().selectAllChildren(root.querySelector('#longPrompt'))
          toast('Select the prompt and copy it manually.')
        }
      }
      if('file' in d)save(bot.id+'-'+market(bot)+'.md',build(bot),'text/markdown')
      if('csv' in d){
        const fields=['entry','exit','units','priceIn','partialDate','partialPrice','finalPrice','priceOut','profit','reason']
        const meta={symbol:market(bot),quote:src.quote,venue:src.name,strategy:bot.id,...config}
        save(bot.id+'-'+market(bot)+'.csv',[[...fields,...Object.keys(meta)].join(','),...r.trades.map(t=>[...fields.map(f=>t[f]),...Object.values(meta)].join(','))].join('\n'),'text/csv')
      }
    }
  }
  const botAction=root.onclick
  root.onclick=e=>{
    if(e.target.closest('[data-connect]'))setupConnect(example)
    else if(e.target.closest('[data-retry]'))location.reload()
    else botAction?.(e)
  }
}
