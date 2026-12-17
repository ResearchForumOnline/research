const fs=require("node:fs"),assert=require("node:assert/strict"),vm=require("node:vm")
const elements=Object.fromEntries(['group','edge','outcome','bars','log','blocks','probes','phase','csv','sub','compare'].map(id=>[id,{value:({group:'both',edge:'all',outcome:'01'})[id],addEventListener(e,fn){this[e]=fn}}]))
const source=fs.readFileSync(__dirname+'/Tuna-9-explorer.html','utf8').split('<script>')[1].split('</script>')[0]
const context={document:{getElementById:id=>elements[id]}}
vm.createContext(context)
vm.runInContext(source,context)
for(const g of ['a','b','both'])for(const e of ['0-1','3-6','7-8','2-5','all']){
 const r=context.selected(g,e)
 assert.equal(r.length,(g==='both'?8:4)*(e==='all'?4:1))
 const totals=[0,0,0,0]
 for(const o of ['00','01','10','11']){
   elements.group.value=g;elements.edge.value=e;elements.outcome.value=o;elements.group.change()
   assert(!elements.bars.innerHTML.includes('NaN'))
   assert.equal((elements.log.innerHTML.match(/<tr>/g)||[]).length,r.length)
   context.sums(r,o).forEach(([n,t,v],i)=>{assert.equal(t,4096*r.length/4);totals[i]+=n})
 }
 assert(totals.every(n=>n===4096*r.length/4))
}
assert.equal((elements.phase.innerHTML.match(/<tr>/g)||[]).length,4)
assert.equal((elements.blocks.innerHTML.match(/<tr>/g)||[]).length,9)
assert.equal((elements.probes.innerHTML.match(/<tr>/g)||[]).length,4)
assert(![elements.blocks,elements.probes,elements.phase].some(e=>e.innerHTML.includes('NaN')))
console.log('60 filter combinations, each denominator and all four phase settings verified.')
