// Two annual population films. All geographical inputs come from the offline atlas.
const fs = require('node:fs')
const path = require('node:path')
const os = require('node:os')
const {execFileSync} = require('node:child_process')
const {rankRegions,drawRankings,exportRanks} = require('./region_ranks')
const {project} = require('../atlas/model')
const root = path.join(__dirname,'..')
const file = name=>path.join(root,name)
const shapes = require('../data/boundaries.json')

function csv(name) {
  // These three generated tables have only codes, numbers and short unquoted flags.
  const [header,...lines] = fs.readFileSync(file(name),'utf8').trim().split(/\r?\n/)
  const fields = header.split(',')
  return lines.map(line=>{
    const values=line.split(',')
    if (values.length!==fields.length || line.includes('"')) throw Error('Unexpected CSV format')
    return Object.fromEntries(fields.map((k,i)=>[k,values[i]]))
  })
}
const nat = csv('results/centres.csv')
const points = new Map(csv('data/nuts_points.csv').filter(p=>p.geo.length===5).map(p=>[p.geo,p]))
const regions = csv('data/nuts_annual.csv').filter(p=>points.has(p.geo)&&p.population)
const codes = [...new Set(nat.map(r=>r.iso2))]
const countryNames = {DE:'Německo',FR:'Francie',IT:'Itálie',ES:'Španělsko',PL:'Polsko',
  RO:'Rumunsko',NL:'Nizozemsko',CZ:'Česko',AT:'Rakousko',IE:'Irsko'}
const offsets = {BE:[-23,5],NL:[-24,-5],LU:[-10,15],SI:[-15,4],HR:[18,13],
  SK:[19,0],HU:[20,8],CZ:[-21,0],AT:[-20,6],DK:[-20,0],PT:[0,-24],
  FI:[24,3],SE:[-24,0],IE:[-20,0],MT:[15,0],CY:[16,0],GR:[24,0],
  BG:[24,0],EE:[17,0],LT:[17,0],LV:[17,0]}
const ink='#142f42', muted='#526977', sea='#f7f9fa', green='#006f67', red='#b94324'
const fixed=(v,d=1)=>v.toFixed(d).replace('.',',')
const pct=v=>(v>=.05?'+':v<=-.05?'−':'')+fixed(Math.abs(v))+' %'
const xy=(lon,lat)=>{
  const [x,y]=project([lon,lat])
  return [+(480+x*.217).toFixed(2),+(489+y*.217).toFixed(2)]
}
const map = codes.map(code=>{
  const d=shapes[code].flat().map(r=>'M'+r.map(([x,y])=>xy(x,y).join(',')).join('L')+'Z').join('')
  return `<path d="${d}" fill-rule="evenodd"/>`
}).join('')
const txt=(x,y,s,size=18,color=ink,bold=400,anchor='start',extra='')=>
  `<text x="${x}" y="${y}" font-size="${size}" font-weight="${bold}" fill="${color}" text-anchor="${anchor}" ${extra}>${s}</text>`
const dot=(x,y,r,fill,stroke='none',sw=1)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`
const rect=(x,y,w,h,fill)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`
const line=(points,color,width)=>`<polyline points="${points.join(' ')}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linejoin="round" stroke-linecap="round"/>`

function movie(regional) {
  const start=regional?2014:1960, end=regional?2025:2026
  const names=countryNames
  const years=Array.from({length:end-start+1},(_,i)=>start+i)
  const rows=regional?regions:nat
  const frames=years.map(year=>{
    const frame={}
    for(const r of rows) {
      if(+r.year!==year) continue
      const code=regional?r.geo:r.iso2, pt=regional?points.get(code):r
      const pop=+(regional?r.population:r.map_population)
      if(!(pop>0)||frame[code]) throw Error('Invalid observation for '+code)
      const [x,y]=regional?xy(+pt.lon,+pt.lat):xy(+pt.pop_lon,+pt.pop_lat)
      frame[code]={code,x,y,pop,borrowed:!regional&&+r.pop_position_year!==year}
    }
    if(Object.keys(frame).length!==(regional?1149:27)) throw Error('Incomplete frame '+year)
    return frame
  })
  const total=frames.map(f=>Object.values(f).reduce((a,r)=>a+r.pop,0))
  const radius=pop=>(regional?4.7:3.85)*Math.sqrt(pop/1e6)
  const limit=regional?12:30
  const palette=['#b44324','#d56b3c','#e49a59','#788c9e','#46a9a0','#118880','#005e5c']
  const shade=v=>palette[v<=-limit?0:v<=-limit/2?1:v<=-.05?2:v<.05?3:v<limit/2?4:v<limit?5:6]
  const order=Object.keys(frames[0]).sort((a,b)=>frames[0][b].pop-frames[0][a].pop)
  const rankings=regional?frames.map(frame=>rankRegions(frames[0],frame)):null
  const trends=regional?[]:Object.keys(names).map(code=>{
    const vals=frames.map(f=>f[code].pop)
    const lo=Math.min(...vals),hi=Math.max(...vals)
    return {code,ys:vals.map(v=>15-30*(v-lo)/(hi-lo))}
  })
  function render(i) {
    const year=years[i], frame=frames[i], delta=code=>100*(frame[code].pop/frames[0][code].pop-1)
    const z=[], width=regional?1600:1400
    z.push(`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="1000" font-family="Noto Sans, sans-serif">`,
      rect(0,0,width,1000,sea),rect(932,0,width-932,1000,'white'),rect(932,0,1,1000,'#d7e0e5'),
      `<g fill="#dde6ea" stroke="#fff" stroke-width="1.8" stroke-linejoin="round">${map}</g>`,
      txt(38,51,regional?'EU 27    /    1 149 REGIONŮ':'EU 27    /    27 STÁTŮ',17,green,700,'start','letter-spacing="2"'),
      txt(33,143,year,98,ink,700,'start','letter-spacing="-5"'),
      txt(40,181,fixed(total[i]/1e6)+' mil. obyvatel',25,ink,600),
      txt(40,212,pct(100*(total[i]/total[0]-1))+' oproti roku '+start,18,muted))
    for(const code of order) {
      const {x,y,pop}=frame[code],r=radius(pop)
      z.push(dot(x,y,r,shade(delta(code)),'#fff',regional?.52:1.55))
    }
    if(regional) {
      drawRankings(z,rankings[i],frames,i,{txt,dot,rect,line,pct,green,red,ink,muted})
      z.push(txt(966,902,'Změna od roku 2014',16,ink,600),
        txt(1328,902,'Plocha kruhu · mil. obyvatel',16,ink,600))
      palette.forEach((c,j)=>z.push(rect(966+44*j,916,44,12,c)))
      for(const [j,label] of ['≤ −12 %','−6 %','0 %','+6 %','≥ +12 %'].entries()) {
        z.push(txt(966+j*77,950,label,14,muted,600,j===0?'start':j===4?'end':'middle'))
      }
      const sizes=[.5,2,7]
      sizes.forEach((v,j)=>{
        const x=1338+j*80,r=radius(v*1e6)
        z.push(dot(x,932,r,'#e1e9ed',muted,1.5),txt(x+r+9,938,fixed(v,v<1?1:0),16,ink,600))
      })
    } else {
      if(i>0) {
        // Anchor every reference ring at the current position. Only area changes.
        for(const {code,x,y} of Object.values(frame)) {
          const r0=radius(frames[0][code].pop)
          z.push(`<circle cx="${x}" cy="${y}" r="${r0}" fill="none" stroke="#173746" stroke-width="1.25" stroke-dasharray="3 3" opacity=".8"/>`)
        }
      }
      for(const code of order) {
        const {x,y}=frame[code]
        const [u,v]=offsets[code]||[0,0]
        const inside=u===0&&v===0
        const anchor=u<0?'end':u>0?'start':'middle'
        z.push(txt(x+u,y+v+5,code,15,inside?'white':ink,700,anchor,
          inside?'':'stroke="#f7f9fa" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'))
      }
      const borrowed=Object.values(frame).filter(r=>r.borrowed).length
      z.push(txt(969,57,'Populační těžiště',33,ink,700),
        txt(970,91,'Vybrané státy dnešní EU',19,muted),
        txt(970,145,'STÁT',14,muted,700),
        txt(1152,145,'VÝVOJ',14,muted,700,'middle'),txt(1255,145,'MIL.',14,muted,700,'end'),
        txt(1365,145,'OD '+start,14,muted,700,'end'))
      trends.forEach(({code,ys},j)=>{
        const y=181+49*j, x=k=>1112+78*k/(years.length-1)
        const d=delta(code),color=d>.05?green:d<-.05?red:muted
        z.push(rect(970,y-24,395,1,'#e1e7eb'),txt(970,y+6,names[code],18,ink,600),
          rect(1112,y+ys[0],78,1,'#d6dee1'),
          line(ys.slice(0,i+1).map((dy,k)=>[x(k),y+dy]),color,2.4),dot(x(i),y+ys[i],3.4,color),
          txt(1255,y+6,fixed(frame[code].pop/1e6,1),18,ink,500,'end'),
          txt(1365,y+6,pct(d),18,color,700,'end'))
      })
      z.push(rect(970,650,395,1,'#d6e0e5'),txt(970,687,'Změna populace od roku '+start,18,ink,700))
      palette.forEach((c,j)=>z.push(rect(970+56*j,706,56,13,c)))
      z.push(txt(970,745,'≤ −'+limit+' %',16,red,600),txt(1166,745,'0 %',16,muted,600,'middle'),
        txt(1082,745,'−'+limit/2+' %',15,red,600,'middle'),txt(1250,745,'+'+limit/2+' %',15,green,600,'middle'),
        txt(1364,745,'≥ +'+limit+' %',16,green,600,'end'),txt(970,790,'Plocha kruhu · miliony obyvatel',18,ink,700))
      const sizes=[5,20,60]
      sizes.forEach((v,j)=>{
        const x=[983,1099,1232][j],r=radius(v*1e6)
        z.push(dot(x,836,r,'#e1e9ed',muted,1.5),txt(x+r+11,842,fixed(v,v<1?1:0),17,ink,600))
      })
      z.push(txt(970,903,'Čárkovaný obrys ukazuje velikost v roce 1960.',16,muted),
        txt(970,929,
          borrowed?'Z jiného roku pochází '+borrowed+' z 27 poloh.':'Všechny polohy vycházejí z roku '+year+'.',16,muted))
    }
    const time=y=>48+828*(y-start)/(end-start)
    z.push(rect(48,922,828,4,'#c8d6dd'),rect(48,922,time(year)-48,4,green))
    const ticks=regional?[2014,2016,2018,2020,2022,2025]:[1960,1970,1980,1990,2000,2010,2020,2026]
    for(const t of ticks) z.push(dot(time(t),924,4,t<=year?green:'#9cafb9'),txt(time(t),954,t,16,muted,600,'middle'))
    z.push(dot(time(year),924,8,green,'white',2),
      txt(38,986,'Eurostat · '+(regional?'NUTS 2024':'INSEE')+' · GISCO     /     Správní hranice © EuroGeographics',14,muted),
      txt(970,986,regional?'Číslo a barva na mapě odpovídají pořadí v příslušném žebříčku.':'Území podle vymezení atlasu EU 27',14,muted),'</svg>')
    return z.join('')
  }
  return {years,render,rankings,name:regional?'regions-2014-2025':'population-1960-2026',fps:regional?'1/3':'5/2'}
}

function renderPNG(svg,png) {
  const input=png+'.svg'
  fs.writeFileSync(input,svg)
  try {
    execFileSync('rsvg-convert',['-o',png,input],{stdio:'inherit'})
  } finally { fs.unlinkSync(input) }
}
function save(film) {
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'eu-gif-'))
  const gif=file('results/'+film.name+'.gif')
  try {
    film.years.forEach((year,i)=>{
      const png=path.join(tmp,i+'.png')
      renderPNG(film.render(i),png)
    })
    execFileSync('ffmpeg',['-v','error','-y','-framerate',film.fps,'-i',path.join(tmp,'%d.png'),
      '-filter_complex','split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle',
      '-loop','0','-final_delay',film.rankings?'600':'300',gif],{stdio:'inherit'})
    if(film.rankings) {
      fs.writeFileSync(file('results/region-rankings.csv'),exportRanks(film.years,film.rankings))
      fs.copyFileSync(path.join(tmp,(film.years.length-1)+'.png'),file('results/regions-2025.png'))
    }
    console.log(gif,fs.statSync(gif).size)
  } finally { fs.rmSync(tmp,{recursive:true,force:true}) }
}

for(const regional of process.argv.includes('--regions')?[true]:[false,true]) {
  const film=movie(regional)
  if(process.argv[2]==='--preview') {
    const i=/^\d+$/.test(process.argv[3])?+process.argv[3]:film.years.length-1
    renderPNG(film.render(i),path.join(os.tmpdir(),film.name+'.png'))
  } else save(film)
}
