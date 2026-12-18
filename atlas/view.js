'use strict'
const $ = id=>document.getElementById(id)
const data = JSON.parse($('data').textContent)
const frames = unpack(data), codes = Object.keys(frames[1960])
const cells = grid(data.shapes,codes), base = mapBase(data.shapes,codes)
const lookup = new Map(cells.map(p=>[p.i+','+p.j,p]))
const names = {AT:'Rakousko',BE:'Belgie',BG:'Bulharsko',CY:'Kypr',CZ:'Česko',DE:'Německo',
  DK:'Dánsko',EE:'Estonsko',ES:'Španělsko',FI:'Finsko',FR:'Francie',GR:'Řecko',
  HR:'Chorvatsko',HU:'Maďarsko',IE:'Irsko',IT:'Itálie',LT:'Litva',LU:'Lucembursko',
  LV:'Lotyšsko',MT:'Malta',NL:'Nizozemsko',PL:'Polsko',PT:'Portugalsko',RO:'Rumunsko',
  SE:'Švédsko',SI:'Slovinsko',SK:'Slovensko'}
const fmt = (v,d=0)=>v.toLocaleString('cs-CZ',{minimumFractionDigits:d,maximumFractionDigits:d})
const sign = v=>(v>0?'+':'')+fmt(v,2)
const area = v=>fmt(v)+' km²'
const state = {year:2024,metric:'pop',selected:'CZ',kind:'gravity',series:'mass',zones:true,overlap:true,lines:true,zoom:1}
let nodes,pairs,stamp,timer,comparison
const slider=$('slider'), map=$('map'), tip=$('tooltip')
const bounds=()=>state.metric==='pop'?[1960,2026]:[2000,2024]

function graph() {
  const {metric,year,selected}=state
  const demo = metric==='pop'
  const [start,end]=bounds()
  const years=Array.from({length:end-start+1},(_,i)=>start+i)
  const series=years.map(y=>frames[y][selected])
  const size=state.series!=='mass'
  const values=size?data.traces[metric][selected].map(r=>r[state.series==='area'?0:1]/1000)
    :series.map(r=>demo?r.population/1e6:r.gdp_share_pct)
  $('seriesMass').textContent=demo?'Populace':'Podíl HDP'
  const forecast=series.map(r=>demo&&!size&&r.forecast_from_previous?r.forecast_from_previous/1e6:null)
  const all=values.concat(forecast.filter(v=>v!=null))
  const min=Math.min(...all), max=Math.max(...all)
  const x=i=>49+274*i/(end-start), y=v=>max===min?49:83-68*(v-min)/(max-min)
  const label=v=>fmt(v,max-min<.1?3:max-min<1?2:1)+(demo||size?'':' %')
  const line=arr=>arr.flatMap((v,i)=>v==null?[]:[x(i)+','+y(v)]).join(' ')
  const at=year-start
  $('chart').innerHTML=`<g font-size="10.5" fill="#536c76">
    <text y="18">${label(max)}</text><text y="86">${label(min)}</text>
    <text x="49" y="106">${start}</text><text x="323" y="106" text-anchor="end">${end}</text></g>
    <path d="M49 15H323M49 83H323" stroke="#dbe5e7"/>
    <polygon points="49,88 ${line(values)} 323,88" fill="#d5efea"/>
    <polyline points="${line(values)}" stroke="#047769" stroke-width="2.2" fill="none"/>
    ${demo&&!size?`<polyline points="${line(forecast)}" stroke="#ad5a27" stroke-width="1.5" stroke-dasharray="4 3" fill="none"/>`:''}
    <path d="M${x(at)} 7V89" stroke="#183640" stroke-dasharray="2 2"/>
    <circle cx="${x(at)}" cy="${y(values[at])}" r="4.5" fill="#133a46" stroke="white" stroke-width="1.5"/>`
  $('chartKey').textContent=size?'Tisíce km²':demo?'Mil. osob · čárkovaně odhad':'Podíl na HDP EU v PPS'
  $('chart').setAttribute('aria-label',names[selected]+', '+$('chartKey').textContent+' '+start+'–'+end)
}

function summary(n) {
  const {year,metric,selected}=state
  const r=n.row, demo=metric==='pop', start=bounds()[0]
  const py=r[metric+'_position_year']
  const delta=demo?r.log_growth_pct:year>start?n.share-frames[year-1][selected].gdp_share_pct:null
  $('amount').textContent=demo?fmt(r.population):fmt(r.gdp_million_pps/1000,1)
  $('unit').textContent=demo?(selected==='FR'?'obyvatel evropské Francie':'obyvatel k 1. lednu'):'mld. PPS'
  $('change').textContent=delta==null?'—':sign(delta)+(demo?' %':' p. b.')
  $('change').style.color=delta<0?'#ab5326':'#00776b'
  $('deltaLabel').textContent=demo?'roční log. růst':'roční změna podílu'
  $('share').textContent=fmt(n.share,2)+' %'
  $('area').textContent=area(n.area)
  $('shared').textContent=area(n.shared)
  const from=Object.keys(frames).map(Number).find(y=>y<=year&&frames[y][selected][metric+'_position_year']===y)
  $('movementLabel').textContent=from?'Posun od r. '+from:'Posun těžiště'
  const ref=from&&frames[from][selected]
  $('move').textContent=from&&py===year?fmt(distance(n.vector,unit(ref[metric+'_lat'],ref[metric+'_lon'])),1)+' km':'—'
  const details=[(py===year?'Poloha ':'Převzatá poloha ')+py+' · NUTS '+(demo?3:r.gdp_level)]
  if(demo&&r.trend_pct!=null) details.push('Trend za 10 let '+sign(r.trend_pct)+' % ročně')
  if(demo&&r.mainland_share_year) details.push('Váha mapy '+fmt(r.map_population)+' osob · podíl '+r.mainland_share_year)
  if(demo&&r.flag) {
    const flag=r.source==='INSEE'?'Předběžný údaj':'Příznak Eurostatu „'+r.flag+'“'
    details.push(r.flag.includes('b')?'<span class="warning">Zlom v časové řadě · '+flag+'</span>':flag)
  }
  if(demo&&py===year&&Math.abs(r.pop_nuts_sum/r.map_population-1)>.01)
    details.push('<span class="warning">Součet regionů se od váhy mapy liší o '+sign(100*(r.pop_nuts_sum/r.map_population-1))+' %.</span>')
  $('origin').innerHTML=details.join('<br>')
  graph()
}

function network(n) {
  const {kind}=state
  const best=ordered(n.links,kind).slice(0,5)
  if(!comparison||comparison===n.code) comparison=partner(best[0]||ordered(n.links,'km')[0],n).code
  $('other').innerHTML=codes.filter(c=>c!==n.code).map(c=>`<option value="${c}">${names[c]}</option>`).join('')
  $('other').value=comparison
  pairChart()
  const value=p=>kind==='gravity'?fmt(p.index,2):kind==='km'?fmt(Math.round(p.km))+' km':area(p.overlap)
  $('partners').innerHTML=best.map(p=>{
    const code=partner(p,n).code
    const ratio=kind==='km'?best[0].km/p.km:p[kind]/best[0][kind]
    return `<button data-code="${code}" title="Vzdálenost ${fmt(p.km,1)} km · překryv ${area(p.overlap)} · z toho vícenásobný ${area(p.triple)}">
      ${names[code]}<span style="width:${100*ratio}%;background:${colors[code]}"></span><b>${value(p)}</b></button>`
  }).join('')||'<p>Žádný překryv při zvoleném prahu.</p>'
  $('caption').textContent={
    gravity:'Index 100 má nejsilnější dvojice EU v daném roce.',
    km:'Delší pruh označuje bližší těžiště. Vzdálenost se měří po povrchu koule.',
    overlap:'Společná plocha včetně vícenásobných průniků. Plochy dvojic se mohou překrývat.'
  }[kind]
}

function pairChart() {
  const {selected,metric,kind,year}=state
  const key=[selected,comparison].sort().join('')
  const idx={gravity:0,km:1,overlap:2}[kind]
  const series=data.traces[metric][key].map(row=>row[idx])
  const [start,end]=bounds(), at=year-start
  const hi=Math.max(...series),lo=Math.min(...series)
  const x=i=>6+318*i/(end-start)
  const y=v=>hi===lo?37:56-34*(v-lo)/(hi-lo)
  const text=kind==='gravity'?'Index '+fmt(series[at],3):kind==='km'?fmt(series[at],2)+' km':area(series[at])
  $('trace').setAttribute('aria-label',names[selected]+' – '+names[comparison]+' '+year+' · '+text)
  $('trace').innerHTML=`<g font-size="11" fill="#435e69">
    <text x="6" y="12">${selected} – ${comparison}  ·  ${year}</text><text x="324" y="12" text-anchor="end" font-weight="bold">${text}</text>
    <text x="6" y="74">${start}</text><text x="324" y="74" text-anchor="end">${end}</text></g>
    <path d="M6 22H324M6 56H324" stroke="#e0e6ea"/>
    <polyline points="${series.map((v,i)=>x(i)+','+y(v)).join(' ')}" fill="none" stroke="#416890" stroke-width="2"/>
    <circle cx="${x(at)}" cy="${y(series[at])}" r="4" fill="#143f46"/>`
}
$('other').onchange=e=>{comparison=e.target.value;pairChart()}
$('trace').onclick=e=>{
  const box=$('trace').getBoundingClientRect(), [min,max]=bounds()
  stop()
  go(min+Math.round((330*(e.clientX-box.left)/box.width-6)/318*(max-min)))
}

function render() {
  const {year,metric,selected,zoom}=state
  if(stamp!==year+metric) {
    nodes=nodesAt(frames[year],metric)
    pairs=influence(nodes,cells)
    stamp=year+metric
  }
  tip.hidden=true
  $('metricLabel').textContent=metric==='pop'?'POPULACE':'HDP V PPS'
  $('year').textContent=year
  const held=nodes.filter(n=>n.row[metric+'_position_year']!==year).length
  $('coverage').textContent=held?'Duté body mají polohu z jiného roku ('+held+' z 27).':'Všech 27 poloh vychází z roku '+year+'.'
  slider.value=year
  $('prev').disabled=year===bounds()[0]
  $('next').disabled=year===bounds()[1]
  $('minus').disabled=zoom===1
  $('plus').disabled=zoom===4
  $('country').value=selected
  map.innerHTML=drawMap(base,cells,nodes,pairs,state)
  const n=nodes.find(x=>x.code===selected)
  summary(n)
  network(n)
}

function stop() {
  clearInterval(timer)
  timer=null
  $('play').textContent='▶'
  $('play').setAttribute('aria-label','Přehrát')
}
function go(y) {
  const [min,max]=bounds()
  state.year=Math.max(min,Math.min(max,y))
  render()
}
function timeline() {
  const [min,max]=bounds()
  slider.min=min
  slider.max=max
  const ticks=state.metric==='pop'?[1960,1980,2000,2026]:[2000,2008,2016,2024]
  $('marks').innerHTML=ticks.map(y=>`<span style="left:${100*(y-min)/(max-min)}%">${y}</span>`).join('')
  go(state.year)
}
function select(code) {
  if(!names[code]) return
  comparison=state.selected
  state.selected=code
  render()
}
function targetCode(ev) { return ev.target.closest('[data-code]')?.dataset.code }
map.setAttribute('viewBox','0 0 850 690')
map.onclick=$('partners').onclick=e=>select(targetCode(e))
map.onpointermove=e=>{
  const code=targetCode(e)
  if(!code) { tip.hidden=true;return }
  const n=nodes.find(n=>n.code===code), r=n.row
  const box=$('mapbox').getBoundingClientRect()
  tip.innerHTML=`<b>${names[code]} · ${fmt(n.share,2)} %</b><br>Dominantní zóna ${area(n.area)}<br>Sdílené území ${area(n.shared)}<br>Poloha ${r[state.metric+'_position_year']} · ${fmt(r[state.metric+'_lat'],2)}° N, ${fmt(r[state.metric+'_lon'],2)}° E`
  if(e.target.tagName==='path') {
    const point=new DOMPoint(e.clientX,e.clientY).matrixTransform(e.target.getScreenCTM().inverse())
    const i=Math.round((point.x-mx(0))/(scale*cell)), j=Math.round((point.y-my(0))/(scale*cell))
    const local=lookup.get(i+','+j)
    if(local) {
      tip.innerHTML+='<hr>V místě dominuje '+names[nodes[local.leader].code]
      if(local.group.length>1) tip.innerHTML+='<br>Překryv · '+local.group.map(k=>nodes[k].code).join(' + ')
    }
  }
  tip.hidden=false
  tip.style.left=Math.max(0,Math.min(box.width-tip.offsetWidth-5,e.clientX-box.left+12))+'px'
  tip.style.top=Math.max(0,e.clientY-box.top-tip.offsetHeight-10)+'px'
}
map.onpointerleave=()=>tip.hidden=true
$('country').innerHTML=codes.slice().sort((a,b)=>names[a].localeCompare(names[b],'cs'))
  .map(c=>`<option value="${c}">${names[c]}</option>`).join('')
$('country').onchange=e=>select(e.target.value)
$('chart').onclick=e=>{
  const box=$('chart').getBoundingClientRect()
  const [min,max]=bounds()
  stop()
  go(min+Math.round((330*(e.clientX-box.left)/box.width-49)/274*(max-min)))
}
for(const [id,key] of [['metric','metric'],['links','kind'],['series','series']]) {
  const buttons=$(id).querySelectorAll('button')
  for(const button of buttons) button.onclick=()=>{
    stop()
    for(const b of buttons) b.setAttribute('aria-pressed',String(b===button))
    state[key]=button.value
    timeline()
  }
}
for(const key of ['zones','overlap','lines']) $(key).onchange=e=>{
  state[key]=e.target.checked
  render()
}
$('plus').onclick=()=>{state.zoom=Math.min(4,state.zoom*2);render()}
$('minus').onclick=()=>{state.zoom=Math.max(1,state.zoom/2);render()}
slider.oninput=()=>{stop();go(+slider.value)}
$('prev').onclick=()=>{stop();go(state.year-1)}
$('next').onclick=()=>{stop();go(state.year+1)}
$('play').onclick=()=>{
  if(timer) return stop()
  const [min,max]=bounds()
  if(state.year===max) go(min)
  $('play').textContent='Ⅱ'
  $('play').setAttribute('aria-label','Pozastavit')
  timer=setInterval(()=>{
    go(state.year+1)
    if(state.year===max) stop()
  },550)
}
$('close').onclick=()=>$('dialog').close()
$('info').onclick=()=>{
  stop()
  $('past').hidden=true
  $('method').hidden=false
  $('dialog').showModal()
  $('dialog').scrollTop=0
}
$('history').onclick=()=>{
  stop()
  const rows=data.history[state.selected].slice().sort((a,b)=>a[0]-b[0])
  const [first,end]=[rows[0][0],rows.at(-1)[0]]
  const max=Math.max(...rows.map(r=>r[1]))
  const tag={secondary_unverified:'neověřeno',official_nso:'statistický úřad',academic:'literatura'}
  const dots=rows.map(([y,p,type])=>`<circle cx="${15+460*(y-first)/(end-first||1)}" cy="${128-116*p/max}" r="3" fill="${type==='secondary_unverified'?'#c16b2c':'#147568'}"><title>${y} · ${fmt(p)}</title></circle>`).join('')
  $('past').innerHTML=`<small>HISTORICKÁ MĚŘENÍ</small><h2>${names[state.selected]} před rokem 1960</h2>
  <p>Body ukazují jednotlivá měření. Území a definice obyvatel se měnily. Oranžové body pocházejí z neověřených sekundárních zdrojů. Tato měření nevstupují do modelu.</p>
  <svg width="100%" viewBox="0 0 490 154"><path d="M12 5V130H480" stroke="#a8bdc2" fill="none"/>${dots}
  <text x="12" y="148">${first}</text><text x="478" text-anchor="end" y="148">${end===first?'':end}</text></svg>
  <table><tr><th>Rok</th><th>Obyvatel</th><th>Zdroj</th><th>Území dle zdroje</th></tr>
  ${rows.map(([y,p,t,territory])=>`<tr><td>${y}</td><td>${fmt(p)}</td><td>${tag[t]}</td><td>${territory.replaceAll('&','&amp;').replaceAll('<','&lt;')}</td></tr>`).join('')}</table>`
  $('past').hidden=false
  $('method').hidden=true
  $('dialog').showModal()
  $('dialog').scrollTop=0
}
timeline()
