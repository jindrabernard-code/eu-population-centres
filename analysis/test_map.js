const assert = require('node:assert/strict')
const model = require('../atlas/model.js')
const {unit,project,inverseVector,distance,influence}=model
for(const [lon,lat] of [[15,50],[-9,39],[25,68]]) {
  assert.ok(distance(unit(lat,lon),inverseVector(...project([lon,lat]))) < .001)
}
// Three equally strong centres at the pole's horizon and a weak fourth.
const nodes=[0,90,180,270].map((lon,id)=>({
  id,vector:unit(0,lon),share:id===1?1:33,links:[],area:0,shared:0
}))
const cells=[{vector:unit(90,0)}]
const pairs=influence(nodes,cells)
assert.deepEqual(cells[0].group,[0,2,3])
assert.equal(pairs.length,6)
for(const p of pairs) {
  const expected=p.a.id===1||p.b.id===1?0:100
  assert.equal(p.triple,expected)
  assert.equal(p.overlap,expected)
}
assert.equal(nodes.reduce((total,n)=>total+n.area,0),100)
