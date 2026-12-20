'use strict'
// The small charts and the enlarged chart share a single hourly candle series per market.
;(() => {
 const id = key => document.getElementById(key)
 const quotes = window.TAPE.feed
 const symbols = Object.keys(quotes)
 const marks = {
  BTC:'<circle cx="12" cy="12" r="12" fill="#f7931a"/><text x="12" y="18" text-anchor="middle" font-size="18" font-family="Arial" font-weight="bold" transform="rotate(14 12 12)" fill="white">₿</text>',
  ETH:'<circle cx="12" cy="12" r="12" fill="#5979de"/><path fill="#fff" d="m12 2-6 10 6 3.4 6-3.4zM6 13l6 8.5 6-8.5-6 3.5z"/><path fill="#b0c5ff" d="M12 2v13.4l6-3.4zM12 16.5v5l6-8.5z"/>',
  SOL:'<circle cx="12" cy="12" r="12" fill="#171924"/><path fill="#4af7ba" d="M7 5h13l-3 3H4z"/><path fill="#68baf4" d="M4 10.5h13l3 3H7z"/><path fill="#b076ff" d="M7 16h13l-3 3H4z"/>',
  XRP:'<circle cx="12" cy="12" r="12" fill="#e1e9f6"/><path stroke="#131723" stroke-width="2.3" fill="none" d="M5 6l4 4q3 2.7 6 0l4-4M5 18l4-4q3-2.7 6 0l4 4"/>'
 }
 const logo = key=>'<svg aria-hidden="true" viewBox="0 0 24 24">'+marks[key]+'</svg>'
 window.TAPE.logo=logo
 id('openOutlook').onclick=()=>id('quotes').close()
 const endpoint = key=>'https://api.exchange.coinbase.com/products/'+key+'-USD/candles?granularity=3600'
 const money = n=>'$'+n.toLocaleString('en-US',{minimumFractionDigits:n<1?4:2,maximumFractionDigits:n<1?4:2})
 const time = at=>at.slice(0,16).replace('T',' ')+' UTC'
 let active='BTC',hours=24
 function change(rows) {
  const pct=100*(rows.at(-1)[4]/rows[0][4]-1)
  return '<span class="'+(pct>=0?'rise':'fall')+'">'+(pct>0?'+':'')+pct.toFixed(2)+'%</span>'
 }
 function spark(key,rows) {
  const closes=rows.map(row=>row[4])
  const low=Math.min(...closes), high=Math.max(...closes)
  const line=closes.map((price,i)=>(i*99/(closes.length-1)).toFixed(1)+','+(33-28*(price-low)/(high-low||1)).toFixed(1)).join(' ')
  return '<svg aria-hidden="true" class="spark '+(closes.at(-1)>=closes[0]?'rise':'fall')+'" viewBox="-1 0 102 40" preserveAspectRatio="none">'+
   '<defs><linearGradient id="shade'+key+'" x2="0" y2="1"><stop stop-color="currentColor" stop-opacity=".22"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></linearGradient></defs>'+
   '<polygon points="0,40 '+line+' 99,40" fill="url(#shade'+key+')"/><polyline points="'+line+'" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
 }
 function draw() {
  const q=quotes[active],rows=q.rows.slice(-hours-1)
  const low=Math.min(...rows.map(a=>a[3])),high=Math.max(...rows.map(a=>a[2]))
  const y=v=>215-192*(v-low)/(high-low||1)
  const dx=550/rows.length
  let svg=''
  for(let i=0;i<=4;i++){
   const level=high-(high-low)*i/4
   svg+='<path stroke="#25303f" stroke-dasharray="3 4" d="M8 '+y(level)+'h548"/><text x="636" y="'+(y(level)+4)+'" text-anchor="end">'+money(level)+'</text>'
  }
  rows.forEach(([t,o,h,l,c],i)=>{
   const x=8+dx*(i+.5),col=c>=o?'#61deb5':'#ff7c92',width=dx*.66
   const stamp=new Date(t*1000).toISOString()
   svg+='<g><title>'+time(stamp)+' · O '+money(o)+' H '+money(h)+' L '+money(l)+' C '+money(c)+'</title><path d="M'+x+' '+y(l)+'V'+y(h)+'" stroke="'+col+'"/><rect x="'+(x-width/2)+'" y="'+Math.min(y(c),y(o))+'" width="'+width+'" height="'+Math.max(1.2,Math.abs(y(c)-y(o)))+'" fill="'+col+'"/></g>'
   if(i%Math.ceil(rows.length/5)===0)svg+='<text x="'+x+'" y="241">'+(hours<72?stamp.slice(11,16):stamp.slice(5,10)+' '+stamp.slice(11,13)+'h')+'</text>'
  })
  id('chart').innerHTML=svg
  id('chart').setAttribute('aria-label',active+' USD hourly candles, '+hours+' hours')
  id('instrument').innerHTML=logo(active)+active+' / USD'
  id('openOutlook').href='#outlook/'+active+'/7'
  id('quotevalue').innerHTML=money(rows.at(-1)[4])+' '+change(rows)
  id('chartinfo').textContent='Coinbase Exchange · 1h · '+(q.live?'Fetched ':'Snapshot ')+time(q.at)
  id('chartcode').textContent="curl -fsSL '"+endpoint(active)+"'"
  for(const el of id('ranges').children)el.setAttribute('aria-pressed',+el.dataset.period===hours)
 }
 function renderTape(){
  let oldest=Date.now(),snapshots=0
  for(const key of symbols){
   const q=quotes[key], rows=q.rows.slice(-25),el=id('pair-'+key)
   oldest=Math.min(oldest,Date.parse(q.at))
   if(!q.live)snapshots++
   el.innerHTML='<div class="pair">'+logo(key)+key+'<span>/ USD</span></div><div class="last">'+money(rows.at(-1)[4])+' '+change(rows)+'</div>'+spark(key,rows)
   el.title='Coinbase Exchange · '+time(q.at)+' · Open candlestick chart'
  }
  id('feedtime').textContent=(snapshots?'24h · Snapshot from '+time(new Date(oldest).toISOString()):'24h · Updated '+new Date(oldest).toISOString().slice(11,16)+' UTC')
  if(id('quotes').open)draw()
 }
 for(const key of symbols){
  const button=document.createElement('button')
  button.id='pair-'+key
  button.onclick=()=>{active=key;hours=24;draw();id('quotes').showModal()}
  id('tape').append(button)
 }
 id('ranges').onclick=e=>{if(e.target.dataset.period){hours=Number(e.target.dataset.period);draw()}}
 window.updateMarket=(key,data)=>{
  if(!Array.isArray(data)||data.length<169)return
  const rows=data.slice(0,169).reverse().map(([t,l,h,o,c])=>[t,o,h,l,c].map(Number))
  if(rows.some(row=>row.some(n=>!Number.isFinite(n))))return
  const at=new Date().toISOString()
  const fresh=Math.abs(Date.now()-rows.at(-1)[0]*1000)<7200000
  quotes[key]={at,rows,live:fresh}
  renderTape()
 }
 async function refresh(){
  if(document.hidden||location.protocol==='file:')return
  for(const key of symbols){
   try{
    const r=await fetch(endpoint(key),{signal:AbortSignal.timeout(10000),credentials:'omit',referrerPolicy:'no-referrer'})
    if(r.ok)window.updateMarket(key,await r.json())
   }catch{/* Retain the dated series when access is interrupted. */}
  }
 }
 renderTape()
 refresh()
 setInterval(refresh,120000)
})()
