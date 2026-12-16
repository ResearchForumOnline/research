// Node.js 20+. No dependencies. Include every labelling of the free states.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read = name => readFileSync(new URL(name,import.meta.url),'utf8').trim().split(/\r?\n/).slice(1)
const expected = new Map(read('mirrors.csv').map(s=>[s.split(',').slice(0,3).join(','),s]))
const symbols = '012345678'
const times = (l,r)=>Array.from(r,d=>l[+d]).join('')
function* involutions(rest, map) {
  if(!rest.length){yield map.join('');return}
  let [i,...others] = rest
  yield* involutions(others,map)
  for (let j of others) {
    const next = map.slice()
    next[i]=String(j); next[j]=String(i)
    yield* involutions(others.filter(a=>a!==j), next)
  }
}
// Multiply on the right and enumerate one length at a time.
function monoid(m,v){
  const all=new Set([symbols.slice(0,m.length)])
  for (const w of all) {
    all.add(times(w,m))
    all.add(times(w,v))
  }
  return all
}
const report={}
for(const swapped of [true,false]){
  let mirrors=0, rules=0
  const counts={}
  for(let n=4;n<=9;n++){
    const id=symbols.slice(0,n)
    const base=swapped?'10'+id.slice(2):id
    for (let m of involutions(Array.from({length:n-2},(_,i)=>i+2),[...base])){
      if(m===id)continue
      mirrors++
      const other=[...m.slice(2)].filter((x,i)=>+x>i+2).length
      const action=swapped?'exchanged':'fixed'
      const hist=Array(9).fill(0)
      let idem=0,commute=0
      for(let bits=0;bits<2**n;bits++){
        let v=bits.toString(2).padStart(n,'0')
        const all=monoid(m,v)
        let size=all.size
        hist[size]++
        rules++
        counts[size]=(counts[size]??0)+1
        const vm=times(v,m)
        const mm=times(m,v)
        if(mm===vm)commute++
        if(times(v,v)===v){idem++; assert.ok(size<=6)}
        if(swapped){
          const b = (v===vm || vm===mm)
          const predicted = !v.includes('0') || !v.includes('1') ? 4 :
             2+(b?2:4)+(v[0]===v[1]?2:0)
          assert.equal(size,predicted)
          assert.equal(all.has('0'.repeat(n)),v[0]===v[1])
        }
      }
      const k=n-other-Number(swapped)
      const line=[n,action,other,k,2**n,hist[3],hist[4],hist[5],hist[6],hist[8],idem,commute]
      assert.equal(line.join(','),expected.get(line.slice(0,3).join(',')))
    }
  }
  report[swapped?'exchanged':'fixed']={mirrors,rules,counts}
}
assert.deepEqual([...monoid('1032','0001')].sort(),read('witness.csv').map(x=>x.replaceAll(',','')).sort())
console.log(JSON.stringify(report,null,2))
