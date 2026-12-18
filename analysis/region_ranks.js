// Short NUTS 2024 labels and map positions for rank badges. Only presentation
// is preselected. Membership and order come from all regional observations.
const labels = {
  AT130:['Vídeň',497,593],
  BG311:['Vidin',609,655], BG312:['Montana',640,649],
  BG315:['Loveč',655,751], BG321:['Veliko Tarnovo',673,643],
  BG322:['Gabrovo',733,734], BG332:['Dobrič',767,648],
  BG334:['Targovište',764,690], BG412:['Sofijská oblast',596,691],
  BG415:['Kjustendil',600,728], BG424:['Smoljan',690,767],
  DE221:['Landshut',429,595], DE232:['Regensburg',483,549],
  DE241:['Bamberg',403,552], DE404:['Postupim',494,450],
  DE502:['Bremerhaven',378,426], DE712:['Frankfurt nad Mohanem',414,558],
  DE721:['Okres Gießen',375,497], DE804:['Schwerin',444,415],
  DE912:['Salzgitter',398,467], DEB21:['Trevír',347,503],
  DED51:['Lipsko',463,530],
  HR022:['Virovitičko-podravska',519,613], HR023:['Požeško-slavonska',504,664],
  HR024:['Brodsko-posavska',547,690], HR026:['Vukovarsko-srijemska',578,620],
  HR028:['Sisačko-moslavačka',479,632],
  IE061:['Dublin',225,400], IE062:['Mid-East',148,423],
  LU000:['Lucembursko',324,552], MT001:['Malta',524,882],
  MT002:['Gozo a Comino',450,855], PL418:['Poznański',545,445],
  PL913:['Warszawski zachodni',610,469], RO322:['Ilfov',723,611],
  SE121:['Uppsala län',555,272], SK010:['Bratislavský kraj',557,556]
}

function rankRegions(base,frame) {
  const regions=Object.values(frame).map(({code,pop,x,y})=>{
    const initial=base[code].pop
    return {code,pop,x,y,initial,change:100*(pop/initial-1)}
  })
  return [1,-1].map(sign=>regions.filter(r=>sign*r.change>0)
    .sort((a,b)=>sign*(b.change-a.change)||a.code.localeCompare(b.code))
    .slice(0,10).map((r,index)=>{
      const [name,bx,by]=labels[r.code]||[r.code,r.x+20,r.y-20]
      return {...r,name,bx,by,rank:index+1,sign}
    }))
}

function drawRankings(z,groups,frames,i,tools) {
  const {txt,dot,rect,line,pct,green,red,ink,muted}=tools
  const badge=(x,y,n,c,r)=>dot(x,y,r,c,'white',1.8)+txt(x,y+5,n,14,'white',700,'middle')
  const rows=groups.flat()
  const color=r=>r.sign===1?green:red
  // The actual points remain fixed. Leader lines allow dense clusters to be read.
  for(const r of rows) {
    const path=[[r.x,r.y],[r.bx,r.by]]
    z.push(line(path,'white',3.6),line(path,color(r),1.6))
  }
  for(const r of rows) {
    const radius=4.7*Math.sqrt(r.pop/1e6)
    z.push(dot(r.x,r.y,radius+2,'white',color(r),1.5),dot(r.x,r.y,radius,color(r)))
  }
  for(const r of rows) z.push(badge(r.bx,r.by,r.rank,color(r),13))
  z.push(txt(961,45,'Změna počtu obyvatel',30,ink,700),
    txt(962,75,'Regiony NUTS 3  ·  procentní změna oproti roku 2014',17,muted))
  if(!rows.length) {
    z.push(txt(966,164,'2014',65,ink,700),
      txt(968,209,'Výchozí rok pro všech 1 149 regionů',24,ink,600),
      txt(968,253,'Pořadí se poprvé zobrazí v roce 2015.',18,muted))
    for (const [k,c] of [green,red].entries()) {
      const cy=398+180*k
      z.push(rect(956,cy-65,618,138,k?'#fcf0ea':'#e5f4f1'),
        txt(982,cy-10,k?'10 největších poklesů':'10 největších nárůstů',23,c,700))
      for(let j=1;j<=10;j++) z.push(badge(996+(j-1)*59,cy+32,j,c,16))
    }
    z.push(txt(968,732,'Čísla na mapě ukážou pořadí regionů.',19,ink,600),
      txt(968,769,'Velikost kruhů odpovídá počtu obyvatel.',18,muted))
    return
  }
  groups.forEach((list,k)=>{
    const y=95+395*k, c=k?red:green
    z.push(rect(956,y,618,38,k?'#fcf0ea':'#e5f4f1'),
      txt(970,y+26,k?'10 největších poklesů':'10 největších nárůstů',19,c,700),
      txt(1326,y+25,'VÝVOJ',13,muted,700,'middle'),
      txt(1455,y+25,'OBYVATEL',13,muted,700,'end'),
      txt(1560,y+25,'ZMĚNA',13,muted,700,'end'))
    list.forEach((r,j)=>{
      const cy=y+56+j*34
      const values=frames.map(f=>f[r.code].pop)
      const lo=Math.min(...values), range=Math.max(...values)-lo
      const x=t=>1290+72*t/(frames.length-1)
      const sy=t=>cy+10-20*(values[t]-lo)/range
      z.push(badge(980,cy,r.rank,c,12),txt(1004,cy+6,r.code.slice(0,2),15,muted,600),
        txt(1042,cy+6,r.name,17,ink,600),
        rect(1290,sy(0),72,1,'#cbd7de'),
        line(values.slice(0,i+1).map((_,t)=>[x(t),sy(t)]),c,2),
        dot(x(i),sy(i),2.8,c),
        txt(1455,cy+6,r.pop.toLocaleString('cs-CZ'),16,ink,500,'end'),
        txt(1560,cy+6,pct(r.change),17,c,700,'end'),
        rect(963,cy+17,606,1,'#e1e7eb'))
    })
  })
}

function exportRanks(years,groups) {
  const lines=['year,direction,rank,nuts3,region,population_2014,population,change_pct']
  groups.forEach((g,i)=>{
    for(const r of g.flat()) {
      lines.push([years[i],r.sign===1?'growth':'decline',r.rank,r.code,r.name,r.initial,r.pop,r.change.toFixed(6)].join(','))
    }
  })
  return lines.join('\n')+'\n'
}

module.exports={rankRegions,drawRankings,exportRanks}
