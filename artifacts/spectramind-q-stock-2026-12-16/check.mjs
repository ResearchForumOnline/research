/** Standalone primary-score check with Node, without the Python grader. */
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
const get=p=>readFileSync(new URL(p,import.meta.url),'utf8')
const parse=p=>JSON.parse(get(p))
const sha=s=>createHash('sha256').update(s,'utf8').digest('hex')
const cases=parse('questions.json')
const settings=parse('results/settings.json')
const aggregate=parse('summary.json')
const arms=['SS','QS','SQ','QQ']
const replies={}
assert.equal(cases.length,64)
assert.equal(new Set(cases.map(x=>x.id)).size,64)
assert.equal(new Set(cases.map(x=>x.prompt)).size,64)
assert.deepEqual(cases.map(x=>sha(x.prompt)),settings.order)
assert.equal(settings.request.max_tokens,128)
assert.equal(settings.request.temperature,0)
const pass=(r,q)=>!r.trace_withheld && r.finish==='stop' && r.answer.trim()===q.answer
for(const arm of arms){
  const rows=get('results/'+arm+'.jsonl').trim().split(/\r?\n/).map(s=>JSON.parse(s))
  assert.equal(rows.length,cases.length)
  replies[arm]=rows.map((r,i)=>{
    const q=cases[i]
    assert.equal(r.arm,arm);assert.equal(q.id,r.id)
    assert.equal(sha(q.prompt),r.prompt_sha256)
    assert.equal(q.prompt_sha256,r.prompt_sha256)
    assert.ok(['length','stop'].includes(r.finish));assert.ok(r.tokens<=settings.request.max_tokens)
    return {id:q.id,pass:pass(r,q),group:q.group,seconds:r.seconds,tokens:r.tokens,cut:r.finish==='length'}
  })
}
function prob(k,n){
  let s=1,t=1
  for(let i=1;i<=k;i++){t*= (n+1-i)/i;s+=t}
  return Math.min(1,2*s/2**n)
}
for(const field of ['all','R','Q','G','L']){
  const sub=a=>replies[a].filter(x=>field==='all'||x.group===field)
  const report=aggregate[field]
  for(const arm of arms){
    const rows=sub(arm),tab=report.totals[arm]
    assert.equal(rows.length,field==='all'?64:16);assert.equal(rows.length,tab.n)
    assert.equal(rows.filter(r=>r.pass).length,tab.exact)
    assert.equal(rows.reduce((z,r)=>z+r.tokens,0),tab.tokens)
    assert.equal(rows.filter(r=>r.cut).length,tab.cut)
    const t=rows.map(x=>x.seconds).sort((a,b)=>a-b)
    assert.ok(Math.abs((t[rows.length/2-1]+t[rows.length/2])/2-tab.median_seconds)<.000051)
  }
  for(const [name,values]of Object.entries(report.pairs)){
    const [a,b]=name.split('_'),l=sub(a),r=sub(b),paired=values.exact
    const gained=r.filter((x,i)=>x.pass&&!l[i].pass).map(x=>x.id),lost=l.filter((x,i)=>x.pass&&!r[i].pass).map(x=>x.id)
    assert.deepEqual(gained,paired.gain);assert.deepEqual(lost,paired.loss)
    assert.equal(gained.length-lost.length,paired.net)
    assert.ok(Math.abs(prob(Math.min(gained.length,lost.length),gained.length+lost.length)-paired.paired_two_sided)<.000000501)
  }
}
console.log('Verified 256 outputs, 64 unique prompt hashes, all primary totals, times and paired comparisons.')
