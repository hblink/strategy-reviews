// A row is [UTC start in seconds, open, high, low, close, base volume].
export const DAY = 86400
export const coins = {
  BTC:'Bitcoin',ETH:'Ethereum',SOL:'Solana',XRP:'XRP',BNB:'BNB',TRX:'TRON',HYPE:'Hyperliquid',ZEC:'Zcash',
  DOGE:'Dogecoin',PEPE:'Pepe',NEAR:'NEAR Protocol',SUI:'Sui',ADA:'Cardano',LTC:'Litecoin',LINK:'Chainlink',
  UNI:'Uniswap',WLD:'Worldcoin',ENA:'Ethena',AVAX:'Avalanche',BCH:'Bitcoin Cash'
}
export const venues={
  coinbase:{name:'Coinbase Exchange',quote:'USD',docs:'https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles'},
  binance:{name:'Binance',quote:'USDT',docs:'https://developers.binance.com/docs/binance-spot-api-docs/rest-api/market-data-endpoints'},
  kucoin:{name:'KuCoin',quote:'USDT',docs:'https://www.kucoin.com/docs-new/rest/spot-trading/market-data/get-klines'}
}
export function venue(symbol){
  if(!Object.hasOwn(coins,symbol))throw Error('Unsupported symbol')
  return venues[['BTC','ETH','SOL','XRP'].includes(symbol)?'coinbase':symbol==='HYPE'?'kucoin':'binance']
}
export const periods=[30,90,180,365,730,1095]
export const availableDays=n=>periods.filter(d=>d+100<=n)
export const stamp = t => new Date(t * 1000).toISOString().slice(0,10)
export const midnight = () => Math.floor(Date.now() / 86400000) * DAY

export function verify(rows) {
  if (!Array.isArray(rows) || !rows.length) throw Error('No daily candles')
  rows.forEach((row, i) => {
    const [t,o,h,l,c,v] = row
    if (row.length!==6 || !row.every(Number.isFinite) || t%DAY || l<=0 || h<Math.max(o,c)
      || l>Math.min(o,c) || v<0) throw Error('Invalid daily bar at '+t)
    if (i && t-rows[i-1][0]!==DAY) throw Error('Gap before '+stamp(t))
  })
  return rows
}
export async function extend(symbol, rows, start, end=midnight()) {
  if (!Object.hasOwn(coins,symbol)) throw Error('Unsupported symbol')
  const result = rows.slice()
  const market=venue(symbol)
  const binance=market===venues.binance,kucoin=market===venues.kucoin
  for (let from = start; from<end; ) {
    const until = Math.min(end, from + (binance||kucoin?990:290)*DAY)
    const params = new URLSearchParams({granularity:'86400',start:from,end:until})
    const url = binance ? `https://data-api.binance.vision/api/v3/klines?symbol=${symbol}USDT&interval=1d&startTime=${from*1000}&endTime=${until*1000-1}&limit=1000`
      :kucoin ? `https://api.kucoin.com/api/v1/market/candles?type=1day&symbol=HYPE-USDT&startAt=${from}&endAt=${until-1}`
      :'https://api.exchange.coinbase.com/products/'+symbol+'-USD/candles?'+params
    let bars
    for (let attempt=0; attempt<3; attempt++) {
      try {
        const res = await fetch(url,{signal:AbortSignal.timeout(9000),credentials:'omit'})
        if (!res.ok) throw Error(market.name+' HTTP '+res.status)
        const json = await res.json()
        bars=kucoin?json.data:json
        if (!Array.isArray(bars) || !bars.length) throw Error('Missing daily prices')
        break
      } catch (err) {
        if (attempt===2) throw err
        await new Promise(resolve=>setTimeout(resolve,500*(attempt+1)))
      }
    }
    const page = new Map(bars.map(row=>{
      const [t,a,b,c,d,v]=row.slice(0,6).map(Number)
      const parsed=binance?[t/1000,a,b,c,d,v]:kucoin?[t,a,c,d,b,v]:[t,c,b,a,d,v]
      return [parsed[0],parsed]
    }))
    for (let t=from;t<until;t+=DAY) {
      if (!page.has(t)) throw Error(symbol+' missing '+stamp(t))
      result.push(page.get(t))
    }
    from=until
  }
  return verify(result)
}

export async function history(symbol, options={}) {
  if (!Object.hasOwn(coins,symbol)) throw Error('Unsupported symbol')
  const url = new URL('./prices/'+symbol+'.json',import.meta.url)
  const rows = verify(url.protocol==='file:' ?
    JSON.parse(await (await import('node:fs/promises')).readFile(url,'utf8')) :
    await (await fetch(url)).json())
  const cutoff=midnight()
  if (rows.at(-1)[0]>=cutoff) throw Error('Data ahead of system clock')
  if (!options.offline && rows.at(-1)[0]+DAY<cutoff) {
    try {
      const start=rows.at(-1)[0]+DAY
      if(url.protocol!=='file:'&&venue(symbol)!==venues.coinbase){
        const res=await fetch('/api/candles?symbol='+symbol+'&start='+start,{signal:AbortSignal.timeout(6500)}).catch(()=>null)
        if(res?.ok&&res.headers.get('content-type')?.includes('application/json')){
          const added=await res.json().catch(()=>null)
          if(Array.isArray(added)&&added[0]?.[0]===start&&added.at(-1)?.[0]+DAY===cutoff)
            return verify(rows.concat(added))
        }
      }
      return await extend(symbol,rows,start,cutoff)
    }
    catch (error) { if(options.strict) throw error }
  }
  return rows
}
