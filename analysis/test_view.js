// Optional offline UI smoke test. Requires jsdom.
const {JSDOM}=require('jsdom')
const fs=require('node:fs'), assert=require('node:assert/strict')
const dom=new JSDOM(fs.readFileSync('results/atlas.html','utf8'),{
  runScripts:'dangerously',
  beforeParse(w) {
    w.HTMLDialogElement.prototype.showModal=function(){this.open=true}
    w.HTMLDialogElement.prototype.close=function(){this.open=false}
    w.addEventListener('error',e=>{console.error(e.error);process.exitCode=1})
  }
})
const w=dom.window, $=id=>w.document.getElementById(id)
function year(y) {
  $('slider').value=y
  $('slider').dispatchEvent(new w.Event('input'))
  assert.equal(+$('year').textContent,y)
}
function change(id,code) {
  $(id).value=code
  $(id).dispatchEvent(new w.Event('change'))
}
assert.equal($('country').options.length,27)
assert.equal($('map').querySelectorAll('g[data-code]').length,27)
assert.equal($('country').value,'CZ')
assert.equal($('partners').firstElementChild.dataset.code,'DE')
assert.ok($('trace').textContent.includes('CZ – DE'))
$('series').lastElementChild.click()
assert.equal($('chartKey').textContent,'Tisíce km²')
$('series').firstElementChild.click()
year(1960)
assert.match($('coverage').textContent,/27 z 27/)
$('metric').lastElementChild.click()
assert.equal($('year').textContent,'2000')
year(2024)
$('links').children[1].click()
assert.equal($('partners').firstElementChild.dataset.code,'AT')
$('links').lastElementChild.click()
assert.equal($('partners').firstElementChild.dataset.code,'DE')
change('other','PL')
assert.match($('trace').textContent,/CZ – PL/)
$('partners').firstElementChild.click()
assert.equal($('country').value,'DE')
$('metric').firstElementChild.click()
change('country','PT')
assert.match($('origin').textContent,/Součet regionů/)
year(2026)
assert.equal($('next').disabled,true)
$('prev').click()
assert.equal($('year').textContent,'2025')
$('plus').click()
$('minus').click()
for (const id of ['zones','overlap','lines']) $(id).click()
$('history').click()
assert.ok($('past').querySelectorAll('circle').length>0)
$('close').click()
$('info').click()
assert.ok($('dialog').open)
assert.ok(!/NaN|undefined/.test($('mapbox').innerHTML+$('trace').innerHTML+$('chart').innerHTML))
console.log('Atlas interactions OK')
dom.window.close()
