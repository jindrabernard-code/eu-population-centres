// Render the same vectors without a browser. Pipe to rsvg-convert for PNG.
const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path')
const read = file=>fs.readFileSync(path.join(__dirname,'..',file),'utf8')
const data = JSON.parse(read('results/atlas.html').split('<script id="data" type="application/json">')[1].split('</script>')[0])
const maps=vm.runInNewContext(read('atlas/model.js')+'\n'+read('atlas/map.js')+`
const frames=unpack(data), codes=Object.keys(frames[2024]), cells=grid(data.shapes,codes)
const base=mapBase(data.shapes,codes)
;['pop','gdp'].map(metric=>{
  const nodes=nodesAt(frames[2024],metric), pairs=influence(nodes,cells)
  return drawMap(base,cells,nodes,pairs,{metric,year:2024,selected:'CZ',kind:'gravity',zones:true,overlap:true,lines:true,zoom:1})
})`,{data})
console.log(`<svg xmlns="http://www.w3.org/2000/svg" width="1700" height="885" font-family="Arial, sans-serif" fill="#133a46">
<rect width="100%" height="100%" fill="white"/>
<text x="35" y="52" font-family="Georgia,serif" font-size="36" font-weight="bold">Těžiště Evropy</text>
<text x="1665" y="52" font-size="22" text-anchor="end">EU 27    /    2024</text>
${maps.map((svg,i)=>`<svg x="${850*i}" y="82" width="850" height="690">${svg.replaceAll('id="','id="m'+i).replaceAll('url(#','url(#m'+i)}
<text x="32" y="48" font-weight="bold" font-size="24">${i?'HDP v PPS':'Populace'}</text></svg>`).join('')}
<path d="M850 82v690" stroke="white" stroke-width="4"/>
<text x="35" y="815" font-size="20">Barva zóny označuje dominantní centrum. Šrafy značí vliv dvou center, oranžová tří a více. Tmavé spojnice ukazují pět nejsilnějších vazeb Česka.</text>
<text x="35" y="853" font-size="17" fill="#536c76">Model gravitační přitažlivosti  ·  Eurostat / INSEE / GISCO  ·  Správní hranice © EuroGeographics</text></svg>`)
