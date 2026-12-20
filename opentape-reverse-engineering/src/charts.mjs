import {stamp,DAY} from './history.mjs'
const precision=v=>Math.abs(v)<.001?9:Math.abs(v)<.1?6:Math.abs(v)<2?4:2
export const money=(v,decimals=precision(v))=>'$'+Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:decimals,maximumFractionDigits:decimals})
export const usd=v=>(v<0?'−':v>0?'+':'')+money(v,2)
export const pct=(v,signed=true)=>(v<0?'−':signed&&v>0?'+':'')+(Math.abs(v)*100).toFixed(2)+'%'
export const direction=v=>v<0?'fall':v>0?'rise':''
export const short=t=>new Date(t*1000).toLocaleDateString('en-US',{timeZone:'UTC',month:'short',day:'numeric'})
const f=n=>n.toFixed(2)
const dots=(data,x,y)=>data.map((v,i)=>f(x(i))+','+f(y(v))).join(' ')

export function equityGraph({id,curve,capital,net}){
  const bottom=Math.min(...curve),top=Math.max(...curve)
  const y=v=>71-64*(v-bottom)/(top-bottom||1)
  const line=dots(curve,i=>i*340/(curve.length-1),y)
  return `<svg class="equity ${direction(net)}" viewBox="0 0 340 80" preserveAspectRatio="none" role="img" aria-label="Account equity, ${money(bottom,0)} low to ${money(top,0)} high">
    <defs><linearGradient id="fill${id}" x2="0" y2="1"><stop stop-color="currentColor" stop-opacity=".22"/><stop offset="1" stop-color="currentColor" stop-opacity=".01"/></linearGradient></defs>
    <path d="M0 ${y(capital)}h340" stroke="#72839c" stroke-opacity=".55" stroke-dasharray="3 4"/>
    <polygon points="0,80 ${line} 340,80" fill="url(#fill${id})"/>
    <polyline points="${line}" stroke="currentColor" stroke-width="1.45" stroke-linejoin="round" fill="none" vector-effect="non-scaling-stroke"/>
    </svg>`
}

export function projection(el,rows,o){
  const w=Math.max(260,el.clientWidth), small=w<530,h=small?234:285
  const right=w-(o.price<.001?93:small?68:84), split=right*.55, left=6
  const history=rows.slice(-Math.min(366,Math.max(8,o.horizon+1)))
  const last=history.at(-1)[0]
  const bounds=history.map(r=>r[4]).concat(o.path.flatMap(p=>[p.low,p.high]))
  const min=Math.min(...bounds), max=Math.max(...bounds)
  const y=v=>h-43-(h-75)*(v-min)/(max-min||1)
  const xPast=i=>left+(split-left)*i/(history.length-1)
  const xNext=i=>split+(right-split)*i/o.horizon
  const next=key=>dots(o.path.map(p=>p[key]),xNext,y)
  const back=next('low').split(' ').reverse().join(' ')
  const target=o.path.at(-1)
  const axes=Array.from({length:5},(_,i)=>{
    const v=min+(max-min)*i/4
    const label=money(v,v>=100?0:precision(o.price))
    return `<path d="M${left} ${y(v)}H${right}" stroke="#839fca33" stroke-dasharray="3 5"/><text x="${w-2}" y="${y(v)+4}" text-anchor="end">${label}</text>`
  }).join('')
  const date=(x,t,anchor)=>`<text x="${x}" y="${h-9}" text-anchor="${anchor}">${short(t)}${o.horizon===365?' ’'+stamp(t).slice(2,4):''}</text>`
  el.innerHTML=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Daily closing prices, central estimate and ${o.band}% model range">
    <defs>
    <linearGradient id="blueArea" x2="0" y2="1"><stop stop-color="#6dafff" stop-opacity=".26"/><stop offset="1" stop-color="#5993ed" stop-opacity="0"/></linearGradient>
    <linearGradient id="fan"><stop stop-color="#6eabff" stop-opacity=".36"/><stop offset="1" stop-color="#a68aff" stop-opacity=".15"/></linearGradient>
    </defs>
    ${axes}
    <path d="M${split} 24V${h-30}" stroke="#bbc4e771" stroke-dasharray="3 4"/>
    <text x="${split}" y="12" text-anchor="middle">Close</text>
    <polygon points="${left},${h-26} ${dots(history.map(r=>r[4]),xPast,y)} ${split},${h-26}" fill="url(#blueArea)"/>
    <polygon points="${next('high')} ${back}" fill="url(#fan)"/>
    <g stroke-linejoin="round" stroke-linecap="round" fill="none">
    <polyline points="${dots(history.map(r=>r[4]),xPast,y)}" stroke="#7cbaff" stroke-width="2.1"/>
    <polyline points="${next('high')}" stroke="#ad9cff88"/>
    <polyline points="${next('low')}" stroke="#ad9cff88"/>
    <polyline points="${next('mid')}" stroke="#c5b6ff" stroke-width="2.1" stroke-dasharray="4 5"/></g>
    <circle cx="${split}" cy="${y(o.price)}" r="4" fill="#9dd1ff" stroke="#22395f" stroke-width="2"/>
    <circle cx="${right}" cy="${y(target.mid)}" r="4" fill="#c5b6ff"/>
    ${date(left,history[0][0],'start')}${date(split,last,'middle')}${date(right,last+o.horizon*DAY,'end')}
    <path class="cursor" stroke="#d7e4ff80" visibility="hidden"/>
    </svg><div class="point" hidden></div>`
  const cursor=el.querySelector('.cursor'),tip=el.querySelector('.point')
  const offset=history.length-1
  let hover=0
  const show=i=>{
    hover=Math.max(-offset,Math.min(o.horizon,i))
    const x=hover>0?xNext(hover):xPast(hover+offset)
    const p=o.path[hover]
    cursor.setAttribute('visibility','visible')
    cursor.setAttribute('d','M'+x+' 22V'+(h-30))
    tip.hidden=false
    tip.style.left=Math.max(1,Math.min(w-173,x-83))+'px'
    tip.innerHTML=stamp(last+hover*DAY)+(hover>0?' · Model<br>'+money(p.mid)+'<br>P'+o.lower+' '+money(p.low)+'<br>P'+o.upper+' '+money(p.high):' · Close<br>'+money(history[hover+offset][4]))
  }
  el.onpointermove=e=>{
    const x=e.clientX-el.getBoundingClientRect().left
    show(Math.round(x<split?(x-split)*offset/(split-left):(x-split)*o.horizon/(right-split)))
  }
  el.onkeydown=e=>{
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault()
      show(hover+(e.key==='ArrowLeft'?-1:1))
    }
  }
  el.onpointerleave=el.onblur=()=>{tip.hidden=true;cursor.setAttribute('visibility','hidden')}
}
