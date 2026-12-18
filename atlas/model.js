// Spherical Lambert azimuthal equal-area coordinates in kilometres, north up.
const R = 6371.0088, rad = Math.PI / 180, cell = 10
const s0 = Math.sin(52*rad), c0 = Math.cos(52*rad)
function project([lon,lat]) {
  const phi = lat*rad, dl = (lon-14)*rad
  const a = Math.sin(phi), b = Math.cos(phi)*Math.cos(dl)
  const k = R*Math.sqrt(2/(1+s0*a+c0*b))
  return [k*Math.cos(phi)*Math.sin(dl), k*(s0*b-c0*a)]
}

function unit(lat,lon) {
  const a = lat*rad, b = (lon-14)*rad
  return [Math.cos(a)*Math.sin(b), Math.sin(a), Math.cos(a)*Math.cos(b)]
}

function inverseVector(x,y) {
  const k = 1-(x*x+y*y)/(2*R*R), w = Math.sqrt((1+k)/2)/R
  return [w*x, k*s0-w*y*c0, k*c0+w*y*s0]
}

function distance(a,b) {
  const dot = a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
  return R*Math.acos(Math.min(1,Math.max(-1,dot)))
}

// Intersect horizontal scanlines with polygon rings (even–odd, including holes).
function grid(shapes,codes) {
  const cells = []
  for (const code of codes) for (const polygon of shapes[code]) {
    const rows = new Map()
    for (const ring of polygon) {
      let [x,y] = project(ring.at(-1))
      for (const pt of ring) {
        const [u,v] = project(pt)
        for(let j=Math.ceil(Math.min(y,v)/cell); j*cell<Math.max(y,v); j++) {
          if (!rows.has(j)) rows.set(j,[])
          rows.get(j).push(x+(u-x)*(j*cell-y)/(v-y))
        }
        x=u; y=v
      }
    }
    for (const [j,xs] of rows) {
      xs.sort((a,b)=>a-b)
      for(let k=0;k<xs.length;k+=2) {
        for(let i=Math.ceil(xs[k]/cell);i*cell<xs[k+1];i++) {
          cells.push({i,j,vector:inverseVector(i*cell,j*cell),code})
        }
      }
    }
  }
  return cells
}

function nodesAt(frame,mode) {
  return Object.entries(frame).map(([code,row],id)=>{
    const lat = row[mode+'_lat'], lon = row[mode+'_lon'], share = row[mode+'_share_pct']
    if (!(share>0)) throw new Error('Missing weight for '+code)
    const [x,y] = project([lon,lat])
    return {code,id,row,share,x,y,vector:unit(lat,lon),area:0,shared:0,links:[]}
  })
}

const soft = 40, threshold = 2/3
function influence(nodes,cells,beta=2) {
  const pairs = [], n = nodes.length
  for (const a of nodes) for (const b of nodes) {
    if (b.id<=a.id) continue
    const km = distance(a.vector,b.vector)
    const gravity = a.share*b.share/(km*km+soft*soft)**(beta/2)
    const link = {a,b,km,gravity,overlap:0,triple:0}
    pairs.push(link)
    a.links.push(link); b.links.push(link)
  }
  const scores = new Float64Array(n)
  for(const p of cells) {
    let best=-1, leader=0
    for (let k=0;k<n;k++) {
      const d = distance(p.vector,nodes[k].vector)
      const score = nodes[k].share / (d*d+soft*soft)**(beta/2)
      scores[k] = score
      if(score>best) { best=score; leader=k }
    }
    nodes[leader].area += cell**2
    p.leader=leader
    p.group=[]
    for(let k=0;k<n;k++) if(scores[k]>=threshold*best) p.group.push(k)
    if(p.group.length<2) continue
    for(const i of p.group) {
      nodes[i].shared+=cell**2
      for(const j of p.group) if(i<j) {
        // Each node's neighbours appear in ID order, omitting itself.
        const pair = nodes[i].links[j-1]
        pair.overlap+=cell**2
        if(p.group.length>2) pair.triple+=cell**2
      }
    }
  }
  const maxGravity = Math.max(...pairs.map(p=>p.gravity))
  for (const p of pairs) p.index = p.gravity/maxGravity*100
  return pairs
}

function unpack(data) {
  return Object.fromEntries(Object.entries(data.frames).map(([year,frame])=>[year,
    Object.fromEntries(Object.entries(frame).map(([code,arr])=>[code,
      Object.fromEntries(data.fields.map((k,i)=>[k,arr[i]]))]))]))
}

if (typeof module !== 'undefined') {
  module.exports = {grid,project,unit,inverseVector,distance,nodesAt,influence,unpack}
}
