const colors = {
  AT:'#8a66a1', BE:'#b06b4d', BG:'#ab758c', CY:'#407393', CZ:'#12877c',
  DE:'#4979ae', DK:'#9475a9', EE:'#478986', ES:'#bd7346', FI:'#5689aa',
  FR:'#479a8c', GR:'#3c9b9e', HR:'#5d9c82', HU:'#4e89a5', IE:'#539477',
  IT:'#b88540', LT:'#8e7cb2', LU:'#72898c', LV:'#be7746', MT:'#b25952',
  NL:'#53957d', PL:'#c5883e', PT:'#6f7fac', RO:'#768e4b', SE:'#779857',
  SI:'#c37c4a', SK:'#ad6577'
}
const pos = {BE:[-24,7],NL:[-24,-5],LU:[-20,14],DE:[-26,3],SI:[-21,6],
  HR:[6,19],SK:[20,0],HU:[20,6],CZ:[0,-21],AT:[-22,5],DK:[-20,0]}
const mapW=850, mapH=690, scale=0.16
const mx=x=>+(mapW/2+(x+90)*scale).toFixed(2)
const my=y=>+(mapH/2+(y+100)*scale).toFixed(2)

function mapBase(shapes, codes) {
  let borders='', neighbours='', graticule=''
  function path(points) {
    return 'M'+points.map(pt=>{
      const [x,y]=project(pt)
      return mx(x)+','+my(y)
    }).join('L')
  }
  for(const [code,polys] of Object.entries(shapes)) {
    if(!polys.length) continue
    const d = polys.map(poly=>poly.map(ring=>path(ring)+'Z').join('')).join('')
    if(codes.includes(code)) borders+='<path data-code="'+code+'" d="'+d+'"/>'
    else neighbours+='<path d="'+d+'"/>'
  }
  for(let lon=-40;lon<=70;lon+=10) graticule+=path(Array.from({length:60},(_,i)=>[lon,20+i]))
  for(let lat=30;lat<=70;lat+=5) graticule+=path(Array.from({length:120},(_,i)=>[i-44,lat]))
  return {borders,neighbours,graticule}
}

function partner(p,node) { return p.a===node?p.b:p.a }
function ordered(list,kind) {
  return list.filter(p=>kind!=='overlap'||p.overlap>0)
    .sort((a,b)=>kind==='km'?a.km-b.km:b[kind]-a[kind])
}

function drawMap(base,cells,nodes,pairs,config) {
  const {selected,metric,year,kind,zones,overlap,lines,zoom}=config
  const focus=nodes.find(n=>n.code===selected)
  const dx=zoom===1?0:mapW/2-zoom*mx(focus.x)
  const dy=zoom===1?0:mapH/2-zoom*my(focus.y)
  const fragments=[]
  const add=html=>fragments.push(html)
  add(`<defs>
    <pattern id="two" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M-1 1L1 -1M0 5L5 0M4 6L6 4" stroke="#43586b" stroke-opacity=".54" stroke-width="1.25"/></pattern>
    <clipPath id="land">${base.borders}</clipPath>
    </defs><rect width="850" height="690" fill="#f3f7f9"/>
    <g transform="translate(${dx},${dy}) scale(${zoom})" font-family="Arial, sans-serif">
    <g fill="#e2e8eb" stroke="#f9fbfc" stroke-width=".8">${base.neighbours}</g>
    <path d="${base.graticule}" stroke="#cddbe0" stroke-width=".5" fill="none"/>
    <g fill="#dbe6e7">${base.borders}</g>
    <g clip-path="url(#land)" pointer-events="none" shape-rendering="crispEdges"> `)
  // Combine consecutive cells along each row to keep the SVG small.
  function raster(label,fill,opacity) {
    const paths={}
    let last=null,end,start,row
    function flush(){
      if(last==null) return
      const w=end-start+1
      paths[last]=(paths[last]||'')+'M'+start+' '+row+'h'+w+'v1h-'+w+'Z'
    }
    for (const p of cells) {
      const current=label(p)
      if (current!==last||p.j!==row||p.i!==end+1) {
        flush()
        start=p.i; row=p.j; last=current
      }
      end=p.i
    }
    flush()
    const size=cell*scale
    add(`<g transform="translate(${mx(0)-size/2},${my(0)-size/2}) scale(${size})" opacity="${opacity}">`)
    for(const [key,d] of Object.entries(paths)) add(`<path fill="${fill(key)}" d="${d}"/>`)
    add('</g>')
  }
  if(zones) raster(p=>p.leader,k=>colors[nodes[k].code],.61)
  if(overlap) raster(p=>p.group.length<2?null:Math.min(3,p.group.length),k=>k==='2'?'url(#two)':'#f9a43c',.84)
  add(`</g><g stroke="white" fill="transparent" stroke-width="${1/zoom}">${base.borders}</g>`)
  if(lines) {
    const top=ordered(focus.links,kind).slice(0,5)
    const global=ordered(pairs,kind).slice(0,22).filter(p=>p.a!==focus&&p.b!==focus)
    for(const p of [...global,...top]) {
      const x=mx(p.a.x), y=my(p.a.y), u=mx(p.b.x), v=my(p.b.y)
      const active=top.includes(p)
      const rank=active?top.indexOf(p):global.indexOf(p)
      const width=active?3-rank*.43:1.75-rank*.05
      const bend=kind==='km'?0:.16
      const d=`M${x},${y}Q${(x+u)/2+(v-y)*bend},${(y+v)/2-(u-x)*bend} ${u},${v}`
      add(`<path d="${d}" fill="none" pointer-events="none" stroke="${active?'#063f43':'#253c52'}" stroke-linecap="round"
        stroke-opacity="${active?.94:.43}" stroke-width="${width/Math.sqrt(zoom)}" ${kind==='km'?'stroke-dasharray="3 3"':''}/>`)
    }
  }
  for(const n of [...nodes.filter(n=>n!==focus),focus]) {
    const isFocus=n===focus
    const [ox,oy]=pos[n.code]||[0,-20]
    const r=3.1+Math.sqrt(n.share)*2.1
    const fixed=n.row[metric+'_position_year']!==year
    const color=isFocus?'#092f37':colors[n.code]
    add(`<g data-code="${n.code}" transform="translate(${mx(n.x)},${my(n.y)}) scale(${1/Math.sqrt(zoom)})">
      ${isFocus?`<circle r="${r+5}" stroke="#092f37" stroke-width="1.8" fill="white"/>`:''}
      <circle r="${r+1}" fill="${color}" stroke="white" stroke-width="1.6"/>
      ${fixed?`<circle r="${r*.6}" fill="white"/>`:''}
      <text x="${ox}" y="${oy+4}" text-anchor="middle" fill="#102f40" font-weight="bold" font-size="12"
       stroke="white" stroke-width="3" stroke-linejoin="round" paint-order="stroke">${n.code}</text>
      <circle r="12" fill="transparent"/></g>`)
  }
  add('</g>')
  return fragments.join('')
}
