'use strict'
const $ = id=>document.getElementById(id)
const {endpoints} = window.TAPE
const icons = {
 grid:'<rect x="3" y="3" width="7" height="7" rx="1.3"/><rect x="14" y="3" width="7" height="7" rx="1.3"/><rect x="3" y="14" width="7" height="7" rx="1.3"/><rect x="14" y="14" width="7" height="7" rx="1.3"/>',
 orbit:'<path d="M10 3c0 6-3 9-8 9 5 0 8 3 8 9 0-6 3-9 8-9-5 0-8-3-8-9Zm9-2v6m-3-3h6m-3 12v5m-2.5-2.5h5"/>',
 bot:'<path d="M12 3v4M2 12v4m20-4v4M9 13v2m6-2v2"/><rect x="4.5" y="7" width="15" height="13" rx="4"/>',
 x:'<path fill="currentColor" stroke="none" d="M18.9 2H22l-7.2 8.25L23.3 22h-6.64l-5.2-6.8L5.5 22H2.3l7.67-8.8L1.7 2h6.8l4.69 6.2zm-1.17 18h1.85L7.49 3.89H5.52Z"/>',
 play:'<circle cx="12" cy="12" r="9.25"/><path d="M10 8.5v7l5.5-3.5Z" fill="currentColor" stroke="none"/>',
 save:'<path d="M6 4a1 1 0 011-1h10a1 1 0 011 1v17l-6-4-6 4Z"/>',
 git:'<path fill="currentColor" stroke="none" d="M12 1a11 11 0 00-3.47 21.44c.55.1.75-.24.75-.53v-2.1c-3.06.67-3.7-1.29-3.7-1.29-.5-1.27-1.22-1.61-1.22-1.61-1-.68.07-.67.07-.67 1.1.08 1.69 1.14 1.69 1.14.98 1.68 2.57 1.2 3.2.91.1-.71.39-1.2.7-1.48-2.44-.28-5-1.22-5-5.44 0-1.2.43-2.18 1.13-2.95-.11-.28-.49-1.4.11-2.91 0 0 .93-.3 3.03 1.13a10.7 10.7 0 015.51 0c2.11-1.43 3.03-1.13 3.03-1.13.6 1.51.22 2.63.11 2.91a4.24 4.24 0 011.14 2.95c0 4.23-2.58 5.16-5.03 5.43.4.34.75 1.01.75 2.04v3.07c0 .3.2.64.76.53A11 11 0 0012 1Z"/>',
 up:'<path d="m6 18 12-12M6 6h12v12"/>',down:'<path d="m6 9 6 6 6-6"/>',
 terminal:'<path d="m4 5 7 7-7 7m9 0h7"/>',download:'<path d="M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5"/>',
 search:'<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',filter:'<path d="M3 7h6m4 0h8M3 17h9m4 0h5"/><circle cx="11" cy="7" r="2"/><circle cx="14" cy="17" r="2"/>',
 copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5V4a1 1 0 00-1-1H4a1 1 0 00-1 1v11a1 1 0 001 1h1"/>',
 close:'<path d="m6 6 12 12M6 18 18 6"/>',run:'<path d="m6 4 14 8-14 8Z" fill="currentColor"/>',
 link:'<path d="M10 14l4-4m-4-2 3-3a4.25 4.25 0 016 6l-3 3m-2 2-3 3a4.25 4.25 0 01-6-6l3-3"/>'
}
const svg=name=>'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+icons[name]+'</svg>'
const icon=name=>'<i data-i="'+name+'">'+svg(name)+'</i>'
document.querySelectorAll('[data-i]').forEach(el=>el.innerHTML=svg(el.dataset.i))
const exchanges=['Coinbase','Binance','Kraken','OKX','Deribit','Bitstamp']
const feeds=['DefiLlama','mempool.space','Blockstream','CoinPaprika','Alternative.me','ECB']
const sources=[...exchanges,...feeds]
const providerLink=name=>'provider/'+name.toLowerCase().replaceAll('.','-')
const badges={
 Coinbase:['#3975ff','<circle cx="12" cy="12" r="11.6" fill="currentColor"/><rect x="7.65" y="7.65" width="8.7" height="8.7" rx="1.6" fill="#fff"/>'],
 Kraken:['#9574ff','<path fill="currentColor" d="M1 13a11 11 0 1 1 22 0v6a1.7 1.7 0 0 1-3.4 0v-5a.625.625 0 1 0-1.25 0v5a1.7 1.7 0 0 1-3.4 0v-5a.625.625 0 1 0-1.25 0v5a1.7 1.7 0 0 1-3.4 0v-5a.625.625 0 1 0-1.25 0v5a1.7 1.7 0 0 1-3.4 0v-5a.625.625 0 1 0-1.25 0v5A1.7 1.7 0 0 1 1 19Z"/>'],
 OKX:['#f0f4ff','<path fill="currentColor" d="M1 1h7v7H1zm15 0h7v7h-7zM8.5 8.5h7v7h-7zM1 16h7v7H1zm15 0h7v7h-7z"/>'],
 Deribit:['#3cd0b9','<path d="M2 6h13a6 6 0 0 1 0 12H2M7 1v5m5-5v5M7 9v6m5-6v6M7 18v5m5-5v5" fill="none" stroke="currentColor" stroke-width="3.25"/>'],
 Binance:['#f5bf24','<path fill="currentColor" d="m12 0 7 7-3 3-4-4-4 4-3-3zm0 24-7-7 3-3 4 4 4-4 3 3zM0 12l3-3 3 3-3 3zm18 0 3-3 3 3-3 3zm-9 0 3-3 3 3-3 3z"/>'],
 Bitstamp:['#83e4b6','<path fill="currentColor" d="M1 2h12q8 0 8 5 0 3-3.1 4.5Q22 13 22 16q0 6-8.5 6H1v-3h3V5H1zm7.7 3.4v4.7H13c2 0 3-1 3-2.4s-1-2.3-3-2.3zm0 8v5.2h4.6c2.6 0 3.6-1.1 3.6-2.6 0-1.6-1-2.6-3.6-2.6z"/>'],
 DefiLlama:['#183155','<path fill="#6dafff" d="M3 2h3l3 6h6l3-6h3v12l-4 7H7l-4-7z"/><path fill="#daeeff" d="m7 14 5-3 5 3-1 5H8Z"/><path fill="#183155" d="M10 14h4l-2 2z"/>'],
 'Alternative.me':['#392b16','<path stroke="#ffbe60" fill="none" stroke-width="2.5" d="M3 18a10 10 0 0 1 18 0M12 17l5-8"/><circle cx="12" cy="17" r="2.5" fill="#ffbe60"/>'],
 'mempool.space':['#17304b','<path fill="#66acff" d="M2 7h5v13H2zm7 4h5v9H9zm7-8h5v17h-5z"/>'],
 Blockstream:['#103145','<path d="m12 2 9 5-9 5-9-5zm-9 9 9 5 9-5m-18 4 9 5 9-5" stroke="#77d0ff" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.7" fill="none"/>'],
 ECB:['#182849','<circle cx="12" cy="12" r="9.3" stroke="#f3d575" stroke-width="1.8" stroke-linecap="round" stroke-dasharray=".1 4.77" fill="none"/><path d="M15.5 7.8c-7.8-4-7.8 12.4 0 8.4M7 10.6h6.5M7 13.4h5.7" stroke="#fff" stroke-width="1.6" stroke-linecap="round" fill="none"/>'],
 CoinPaprika:['#421b26','<path fill="#ff6b78" d="M16 6c2 0 4 1 4 4 0 6-8 11-18 10 6-2 9-5 9-10 0-2 2-4 5-4Z"/><path d="M13 7c1-2 5-2 6 0m-3-1 2-4" fill="none" stroke="#83e3b2" stroke-linecap="round" stroke-width="2"/>']
}
function badge(v){
 const [color,d]=badges[v],bg=exchanges.includes(v)?'transparent':color
 return '<span aria-hidden="true" class="logo" style="background:'+bg+';color:'+(exchanges.includes(v)?color:'white')+'">'+(d.startsWith('<')?'<svg viewBox="0 0 24 24">'+d+'</svg>':d)+'</span>'
}
const tourVideo=$('movie').querySelector('video')
const chapters=[...$('movie').querySelectorAll('[data-seek]')]
function playTour(seconds){
 tourVideo.currentTime=seconds
 tourVideo.play().catch(()=>{})
}
$('watch').onclick=()=>{
 $('movie').showModal()
 playTour(0)
}
for(const chapter of chapters)chapter.onclick=()=>playTour(Number(chapter.dataset.seek))
tourVideo.addEventListener('timeupdate',()=>{
 const active=chapters.filter(chapter=>Number(chapter.dataset.seek)<=tourVideo.currentTime).at(-1)
 for(const chapter of chapters){
  if(chapter===active)chapter.setAttribute('aria-current','true')
  else chapter.removeAttribute('aria-current')
 }
})
$('movie').onclose=()=>tourVideo.pause()
for(const modal of document.querySelectorAll('dialog'))modal.addEventListener('click',e=>{
 if(e.target!==modal)return
 const rect=modal.getBoundingClientRect()
 if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)modal.close()
})
const mobile=matchMedia('(max-width:760px)')
let saved=new Set()
try{saved=new Set(JSON.parse(localStorage.getItem('opentape')||'[]').filter(id=>endpoints.some(e=>e.id===id)))}catch{}
let cat='All',onlySaved=false,lang='Python',selected=endpoints[0],collapsed=mobile.matches
let provider=selected.provider,view='Exchanges'
let timer,request
function toast(message){
 const t=$('toast')
 t.textContent=message
 ;(document.querySelector('dialog[open]')||document.body).append(t)
 t.className='visible';clearTimeout(timer);timer=setTimeout(()=>t.className='',1900)
}
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
function highlight(code){
 return esc(code).replace(/"(?:\\.|[^"\\])*"|'[^'\n]*'|\b(?:from|import|with|as|print|const|await|if|throw|new|curl|true|false|null)\b|\b\d+(?:\.\d+)?\b/g,(m,i,s)=>{
 const cls=/^['"]/.test(m)?(s[i+m.length]===':'?'key':'str'):/^\d/.test(m)?'num':'kw'
 return '<span class="'+cls+'">'+m+'</span>'
 })
}
const examples=e=>({
 Python:'import json, urllib.request\n\nurl = "'+e.url+'"\nwith urllib.request.urlopen(url, timeout=15) as r:\n    print(json.load(r))',
 JavaScript:'const res = await fetch("'+e.url+'");\nif (!res.ok) throw new Error(res.statusText);\nconsole.log(await res.json());',
 cURL:"curl -fsSL --max-time 15 '"+e.url+"'"
})
const prompt=e=>'Use OpenTape market_get with id "'+e.id+'". Check '+e.field+' and explain the latest reading with units, source URL and UTC time. '+e.guide+' If the request fails, report the error.'
function copyButton(id,label){return '<button class="copy" data-copy="'+id+'" aria-label="Copy '+label+'" title="Copy '+label+'">'+icon('copy')+'</button>'}
function showCode(){
 $('tabs').innerHTML=Object.keys(examples(selected)).map(l=>'<button data-lang="'+l+'" aria-pressed="'+(lang===l)+'">'+l+'</button>').join('')+copyButton('code','code')
 $('code').innerHTML=highlight(examples(selected)[lang])
}
function showDetails(){
 request?.abort()
 const e=selected
 $('details').innerHTML='<div class="sidehead"><div class="request-title"><span>'+e.provider+' <b>/</b> '+e.category+'</span><h2>'+e.name+'</h2></div><a class="docs" target="_blank" rel="noopener" href="'+e.docs+'">Docs '+icon('up')+'</a><button class="mobile" data-collapse aria-label="Close details">'+icon('close')+'</button></div><p>'+e.description+'</p>'+
 '<div class="url"><span>GET</span><a href="'+e.url+'" title="'+e.url+'" id="endpoint" target="_blank" rel="noopener">'+esc(e.url)+'</a>'+copyButton('endpoint','URL')+'</div>'+
 '<div class="codebox"><div class="tabs" id="tabs"></div><pre id="code"></pre></div>'+
 '<button class="primary" id="run">'+icon('run')+'Run request</button>'+
 '<div class="resp"><div class="resphead">Response <small id="status" role="status"></small><span id="jsoncopy"></span></div><div class="hint" id="hint"><code>'+esc(e.field)+'</code>'+e.guide+'</div><pre hidden id="result" tabindex="0"></pre></div>'+
 '<div class="bottom"><button data-copy="prompt" id="copyai">'+icon('terminal')+'Copy prompt</button><button data-copy="share">'+icon('link')+'Share</button><span>Public GET</span></div>'
 $('prompt').textContent=prompt(e)
 showCode()
 $('details').scrollTop=0
 $('run').onclick=run
}
function setHash(id){
 try{history.replaceState(null,'',location.pathname+location.search+(id?'#'+id:''))}catch{location.hash=id}
}
const glyphs={
 candles:'<path d="M6 2v5m0 8v5M3.5 7h5v8h-5zM17 4v6m0 9v3m-2.5-12h5v9h-5z"/>',
 depth:'<path d="M3 5h11m-4 5h11M3 15h8m-4 5h14"/>',
 series:'<path d="M2 13h4l3-9 5 16 3-10 2 3h3"/>',
 stats:'<path d="M4 20V10m5 10V4m6 16v-7m5 7V7"/>',
 trades:'<path d="M3 7h17l-4-4m5 14H4l4 4"/>',
 rate:'<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M4 20 20 4"/>',
 clock:'<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 3"/>'
}
Object.assign(icons,glyphs)
function dataIcon(id){
 if(/candles/.test(id))return 'candles'
 if(/depth|best-bid|contracts|pair|chains/.test(id))return 'depth'
 if(/trades|minute|spreads/.test(id))return 'trades'
 if(/funding|volatility|difficulty|fees/.test(id))return 'rate'
 if(/stats|interest|global|hashrate|height|bitcoin|sentiment/.test(id))return 'stats'
 if(/ethereum|solana/.test(id))return 'clock'
 return 'series'
}
const groupOf=p=>exchanges.includes(p)?'Exchanges':'Data sources'
function entry(e,opened){
 const active=Boolean(e===selected&&opened)
 return '<div class="entry '+(active?'active':'')+'" id="row-'+e.id+'">'+
  '<button class="endpoint" aria-pressed="'+active+'" data-id="'+e.id+'">'+icon(dataIcon(e.id))+esc(e.name)+'</button>'+
  '<span class="tag '+e.category.toLowerCase()+'">'+e.category+'</span>'+
  '<button class="bookmark" data-save="'+e.id+'" aria-pressed="'+saved.has(e.id)+'" aria-label="Save '+e.provider+' '+e.name+'">'+icon('save')+'</button></div>'
}
function render(scroll=false){
 const query=$('query').value.toLowerCase().trim(), terms=query.split(/\s+/)
 const hits=endpoints.filter(e=>(!onlySaved||saved.has(e.id))&&(cat==='All'||e.category===cat)&&terms.every(w=>[e.id,e.provider,e.name,e.description,e.category,e.url,e.guide].join(' ').toLowerCase().includes(w)))
 const grouped=new Map(sources.map(p=>[p,hits.filter(e=>e.provider===p)]).filter(([,rows])=>rows.length))
 const available=[...grouped.keys()]
 const browsing=!query&&!onlySaved
 if(browsing&&view!=='All'&&!available.some(p=>groupOf(p)===view)&&available.length)view=groupOf(available[0])
 const showAll=!browsing||view==='All'
 const visible=showAll?available:available.filter(p=>groupOf(p)===view)
 if(!visible.includes(provider))provider=visible[0]||''
 const rows=showAll?hits:(grouped.get(provider)||[])
 if(!rows.includes(selected)){
  selected=rows[0]||endpoints[0]
  collapsed=mobile.matches
  setHash('')
 }
 if(showAll&&rows.length)provider=selected.provider
 const opened=rows.length&&!(mobile.matches&&collapsed)
 $('savedcount').textContent=saved.size
 $('saved').setAttribute('aria-pressed',onlySaved)
 $('filters').innerHTML=['All','Spot','Futures','On-chain','DeFi','Insights'].map(n=>'<button data-cat="'+n+'" aria-pressed="'+(cat===n)+'">'+n+'</button>').join('')
 const head=$('browse')
 head.innerHTML=browsing?['Exchanges','Data sources','All'].map(name=>{
   const count=name==='All'?hits.length:available.filter(p=>groupOf(p)===name).length
   return '<button data-view="'+name+'" aria-pressed="'+(view===name)+'" '+(!count?'disabled':'')+'>'+(name==='All'?'All endpoints':name)+' <span>'+count+'</span></button>'
 }).join(''):'<strong>'+(onlySaved?'Saved':'Search results')+' <span>'+hits.length+'</span></strong><button data-reset>Clear '+icon('close')+'</button>'
 $('venues').hidden=showAll
 $('venues').innerHTML=showAll?'':visible.map(p=>'<button data-venue="'+p+'" aria-pressed="'+(provider===p)+'" title="'+p+' · '+grouped.get(p).length+' requests">'+badge(p)+'<span>'+p+'</span></button>').join('')
 $('summary').textContent=showAll?hits.length+' results':provider+' · '+rows.length+' endpoints'
 const details=$('details')
 details.hidden=!opened
 if($('list').contains(details))document.querySelector('.desk').append(details)
 const pack=p=>grouped.get(p).map(e=>entry(e,opened)).join('')
 $('list').innerHTML=!rows.length?'<div class="empty">'+(onlySaved&&!saved.size?'Use the bookmark icon to save an endpoint.':'No matching endpoints.')+'<button data-reset>Show all endpoints</button></div>':
  showAll?available.map(p=>'<section class="group"><h3>'+badge(p)+p+' <small>'+grouped.get(p).length+'</small></h3>'+pack(p)+'</section>').join(''):
  '<div class="collection"><span>'+rows.length+(rows.length===1?' endpoint':' endpoints')+'</span><button data-copy="provider" aria-label="Copy link to '+provider+'">'+icon('link')+'Copy link</button></div>'+pack(provider)
 if(!opened){request?.abort();return}
 if(mobile.matches)$('row-'+selected.id).after(details)
 if(details.dataset.item!==selected.id){details.dataset.item=selected.id;showDetails()}
 if(scroll&&mobile.matches)$('row-'+selected.id).scrollIntoView({block:'start'})
 if(scroll&&!mobile.matches&&location.hash){
  const row=$('row-'+selected.id), rect=row.getBoundingClientRect()
  if(rect.bottom>innerHeight||rect.top<0)row.scrollIntoView({block:'center'})
 }
}
let routeVersion=0
function section(mode){
 document.querySelectorAll('[data-section]').forEach(a=>{
  if(a.dataset.section===mode)a.setAttribute('aria-current','page')
  else a.removeAttribute('aria-current')
 })
 $('directory').hidden=mode!=='apis'
 $('lab').hidden=mode==='apis'
 document.body.classList.toggle('research',mode!=='apis')
 document.title='OpenTape — '+({apis:'Free Trading APIs',outlook:'AI Outlook',bots:'Bot Prompts'})[mode]
}
async function route(){
 const hash=location.hash.slice(1)
 const version=++routeVersion
 const mode=hash.split(/[/?]/)[0]
 if(mode==='outlook'||mode==='bots'){
  request?.abort()
  section(mode)
  window.scrollTo(0,0)
  $('lab').innerHTML='<p role="status">Loading market data…</p>'
  try{
   const {mount}=await import('./lab/ui.mjs')
   if(version===routeVersion)await mount({root:$('lab'),mode,hash,icon,toast,active:()=>version===routeVersion})
  }catch(error){
   if(version===routeVersion)$('lab').innerHTML='<p role="alert">Could not load market data. '+esc(error.message)+'</p><button class="secondary" id="retryLab">Try again</button>'
  }
  return
 }
 section('apis')
 if(hash==='apis')window.scrollTo(0,0)
 const item=endpoints.find(e=>e.id===hash)
 const p=sources.find(n=>providerLink(n)===hash)
 clearFilters()
 selected=item||endpoints.find(e=>e.provider===p)||endpoints[0]
 provider=selected.provider
 view=groupOf(provider)
 collapsed=mobile.matches&&!item
 render(!!item)
 if(p||item&&!mobile.matches)document.querySelector('.tools').scrollIntoView({block:'start'})
}
let responseText=''
async function run(){
 const e=selected,runBtn=$('run'),result=$('result'),status=$('status')
 const ctrl=request=new AbortController()
 const timeout=setTimeout(()=>ctrl.abort(),15000),start=performance.now()
 $('hint').hidden=true;$('jsoncopy').innerHTML='';result.hidden=true;status.className=''
 runBtn.disabled=true;runBtn.textContent='Requesting…';status.textContent='Waiting for '+e.provider
 try{
  const res=await fetch(e.url,{signal:ctrl.signal,credentials:'omit',referrerPolicy:'no-referrer',cache:'no-store'})
  if(!res.ok)throw Error('HTTP '+res.status)
  const data=await res.json()
  if(data.error?.length||data.error?.message||data.code&&data.code!=='0')throw Error('Provider error. Check the source URL.')
  if(ctrl!==request)return
  responseText=JSON.stringify(data,null,2)
  result.innerHTML=highlight(responseText.slice(0,5000))+(responseText.length>5000?'\n… Preview limited. Copy for full JSON.':'')
  status.textContent=res.status+' OK · '+Math.round(performance.now()-start)+' ms'
  $('jsoncopy').innerHTML=copyButton('json','full JSON')
  if(e.id==='btc-candles')window.updateMarket('BTC',data)
 }catch(err){
  status.className='failed';status.textContent=ctrl.signal.aborted?'Timed out':err instanceof TypeError?'Network error':err.message
  result.textContent='Could not retrieve data from '+e.provider+'. Check provider availability or try the cURL command in a terminal.'
 }finally{
  clearTimeout(timeout);runBtn.disabled=false;runBtn.innerHTML=icon('run')+'Run request';result.hidden=false
 }
}
function clearFilters(){cat='All';onlySaved=false;$('query').value=''}
function reset(){clearFilters();view='All';setHash('');render()}
$('query').oninput=()=>{setHash('');render()}
$('saved').onclick=()=>{
 if($('directory').hidden){routeVersion++;section('apis')}
 const enable=!onlySaved
 clearFilters()
 onlySaved=enable
 view=groupOf(selected.provider)
 setHash('');render()
 document.querySelector('.tools').scrollIntoView({block:'start'})
}
$('path').oninput=()=>{$('config').textContent=JSON.stringify({mcpServers:{opentape:{command:'node',args:[$('path').value.trim()||$('path').placeholder,'mcp']}}},null,2)}
$('agent').onclick=()=>{$('path').oninput();$('prompt').textContent=prompt(selected);$('connect').showModal()}
$('openBots').onclick=()=>$('connect').close()
document.addEventListener('keydown',e=>{if(e.key==='/'&&!$('directory').hidden&&!document.querySelector('dialog[open]')&&e.target!==$('query')){e.preventDefault();$('query').focus()}})
document.addEventListener('click',async event=>{
 const el=event.target.closest('button')
 if(!el)return
 if(el.id==='retryLab')route()
 const d=el.dataset
 if('close' in d)el.closest('dialog').close()
 if('collapse' in d){collapsed=true;setHash('');render()}
 if('reset' in d)reset()
 if(d.cat){cat=d.cat;setHash('');render();$('filters').querySelector('[aria-pressed=true]')?.focus({preventScroll:true})}
 if(d.view){
  view=d.view
  setHash('');render()
  $('browse').querySelector('[aria-pressed=true]')?.focus({preventScroll:true})
 }
 if(d.venue){
  provider=d.venue
  collapsed=mobile.matches
  render()
  setHash(cat==='All'?providerLink(provider):selected.id)
  $('venues').querySelector('[aria-pressed=true]')?.focus({preventScroll:true})
 }
 if(d.id){
  collapsed=mobile.matches&&selected.id===d.id&&!collapsed
  selected=endpoints.find(e=>e.id===d.id);provider=selected.provider;setHash(collapsed?'':d.id);render(true)
 }
 if(d.save){
  if(saved.has(d.save))saved.delete(d.save);else saved.add(d.save)
  try{localStorage.setItem('opentape',JSON.stringify([...saved]))}catch{toast('Saved for this session')}
  render()
 }
 if(d.lang){lang=d.lang;showCode()}
 if(d.copy){
  const base=location.protocol==='file:'?'https://opentape-nekt0.vercel.app/':location.href.split('#')[0]
  const value=el.id==='copyai'?prompt(selected):d.copy==='provider'?base+'#'+providerLink(provider):d.copy==='share'?base+'#'+selected.id:d.copy==='json'?responseText:$(d.copy).textContent
  try{
   await navigator.clipboard.writeText(value)
   const old=el.innerHTML
   el.innerHTML='✓ Copied';setTimeout(()=>{el.innerHTML=old},1150)
  }catch{toast('Clipboard unavailable. Select the text to copy.')}
 }
})
mobile.addEventListener('change',()=>{if(!$('directory').hidden){collapsed=false;render()}})
window.addEventListener('hashchange',route)
// A tab left open overnight must roll over when the next UTC candle closes.
let displayedDay=Math.floor(Date.now()/86400000),lastRetry=0
function refreshOutlook(){
 if(document.hidden||!location.hash.startsWith('#outlook')||document.querySelector('dialog[open]'))return
 const day=Math.floor(Date.now()/86400000)
 const stale=$('lab').querySelector('.stale')&&Date.now()-lastRetry>=300000
 if(day===displayedDay&&!stale)return
 displayedDay=day
 lastRetry=Date.now()
 route()
}
document.addEventListener('visibilitychange',refreshOutlook)
setInterval(refreshOutlook,60000)
route()
