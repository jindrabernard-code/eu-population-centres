// Compute every year with the same model used interactively by the map.
const fs = require('node:fs')
const path = require('node:path')
const {grid, nodesAt, influence, unpack} = require('../atlas/model.js')
const file = name=>path.join(__dirname,'../results',name)
const data = JSON.parse(fs.readFileSync(0,'utf8'))
const frames = unpack(data), cells = grid(data.shapes,Object.keys(frames[1960]))
const zones = ['year,metric,iso2,dominant_km2,shared_km2']
const links = ['year,metric,a,b,distance_km,gravity_index,overlap_km2,multiway_km2']
const traces = {pop:{},gdp:{}}
for(const [year,frame] of Object.entries(frames)) {
  for(const metric of ['pop','gdp']) {
    if(!frame.AT[metric+'_share_pct']) continue
    const nodes = nodesAt(frame,metric)
    for(const p of influence(nodes,cells)) {
      links.push([year,metric,p.a.code,p.b.code,p.km.toFixed(2),p.index.toFixed(6),p.overlap,p.triple].join(','))
      const trace = traces[metric][p.a.code+p.b.code] ??= []
      trace.push([+p.index.toFixed(3),+p.km.toFixed(2),p.overlap])
    }
    for(const n of nodes) {
      zones.push([year,metric,n.code,n.area,n.shared].join(','))
      const trace = traces[metric][n.code] ??= []
      trace.push([n.area,n.shared])
    }
  }
}
fs.writeFileSync(file('zones.csv'),zones.join('\n')+'\n')
fs.writeFileSync(file('connections.csv'),links.join('\n')+'\n')
process.stdout.write(JSON.stringify(traces))
