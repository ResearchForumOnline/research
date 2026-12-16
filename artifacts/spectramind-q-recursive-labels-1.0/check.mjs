// Recompute all public source scores and paired changes from the released prediction matrix.
// No packages required. The CSV data use only plain numeric or ASCII fields.
import {strict as assert} from 'node:assert'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const base=process.argv[2]||'results'
function read(name){
 const [head,...data]=readFileSync(base+'/'+name+'.csv','utf8').trim().split(/\r?\n/).map(x=>x.split(','))
 return data.map(row=>{assert.equal(row.length,head.length);return Object.fromEntries(head.map((k,i)=>[k,row[i]]))})
}
const key=(a,b)=>a+','+b
const source=new Map()
for(let a=1;a<=64;a++)for(let b=1;b<=64;b++){
 const match=[]
 for(let d=1;d<=8;d++)if(a%d===0&&b%d===0&&a/d<=8&&b/d<=8)match.push(d)
 if(match.length)source.set(key(a,b),match.join(''))
}
const hashed=p=>createHash('sha256').update('smq-recursion-v1|'+p.replace(',','|')).digest('hex')
const fold=new Map([...source.keys()].sort((a,b)=>hashed(a)<hashed(b)?-1:1).map((k,i)=>[k,''+(i%5)]))
const pred=read('predictions'),scores=read('curves'),paired=read('paired'),folds=read('folds')
assert.equal(pred.length,422*6);assert.equal(scores.length,120);assert.equal(folds.length,300);assert.equal(paired.length,180)
for(const p of pred){
 let k=key(p.a,p.b)
 assert.equal(p.original_digits,source.get(k))
 assert.equal(p.test_fold,p.evaluation==='whole'?'':fold.get(k))
}
const group=(rate,scope)=>pred.filter(p=>p.rate===rate&&p.evaluation===scope)
for(const s of [...scores,...folds]){
 let items=group(s.rate,s.evaluation??'heldout').filter(p=>s.fold===undefined||p.test_fold===s.fold)
 let col=s.arm+s.round
 let h=0,n=0,u=0,prev=0
 assert.equal(new Set(items.map(p=>key(p.a,p.b))).size,items.length)
 for(let p of items){
  let y=p.original_digits
  assert(/^[1-8]$/.test(p[col]))
  let hit=+y.includes(p[col])
  h+=hit;n+=y.length;if(y.length===1)u+=hit
  if(+s.round>=1 && p[col]===p[+s.round===1?'warm0':s.arm+(+s.round-1)])prev+=y.length
 }
 assert.deepEqual([items.length,n,h,u,h-u],[s.keys,s.rows,s.matches,s.singleton_matches,s.ambiguous_matches].map(Number))
 if(s.evaluation==='whole'&&+s.round>=1)assert.equal(prev,+s.previous_choice_matches)
 if(s.fold!==undefined)assert.equal(n+Number(s.fit_rows),512)
}
for(let s of paired){
 let win=0,loss=0,same=0,wrong=0
 for(let p of group(s.rate,s.evaluation))for(let digit of p.original_digits){
  let a=p[s.arm+s.round]===digit,b=p[s.comparison==='warm'?'warm0':'original'+s.round]===digit
  if(a&&b)same++;else if(a)win++;else if(b)loss++;else wrong++
 }
 assert.deepEqual([win,loss,win-loss,same,wrong],[s.gain,s.loss,s.net,s.same_correct,s.same_wrong].map(Number))
 assert.equal((win-loss)*100/512,+s.net_pp)
}
console.log('Recomputed',scores.length,'summary rows,',folds.length,'fold rows and',paired.length,'paired comparisons on',source.size,'keys.')
