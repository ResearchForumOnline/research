// Exact cross-check of every limiting block, using partitions of q/n.
// BigInt keeps each cell count integral on a grid aligned to all cutoffs.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read = name => readFileSync(new URL(name,import.meta.url),'utf8').trim().split(/\r?\n/).slice(1)
function gcd(a,b){while(b)[a,b]=[b,a%b];return a}
const lcm=(a,b)=>a/gcd(a,b)*b
function covered(n,divs,base=1n,from=0){
  let total=0n
  for(let i=from;i<divs.length;i++){
    const d=lcm(base,divs[i])
    total+=n/d-covered(n,divs,d,i+1)
  }
  return total
}
const blocks=read('blocks.csv')
let L=0n, period=1n
const terms=[]
for (const line of blocks){
  L++;period=lcm(period,L)
  let hits=0n
  // N=period^2 is divisible by g times every candidate divisor lcm.
  const N=period*period
  for(let g=1n;g<=L;g++){
    // On the open-left interval ((j-1)/g, j/g], only s>=j can work.
    for(let j=1n;j<=g;j++){
      const raw=[]
      for(let s=j;s<=L;s++)if(s!==g)raw.push(s/gcd(g,s))
      const ds=[...new Set(raw)].filter(a=>!raw.some(b=>b<a && a%b===0n))
      hits+=covered(N/g,ds)
    }
  }
  const [c,x]=line.split(','),[p,r='1']=x.split('/')
  assert.equal(L,BigInt(c))
  assert.equal(hits*BigInt(r),BigInt(p)*N)
  terms.push([hits,N])
}
assert.equal(Number(L),24)
// Positive rational arithmetic to verify lower/upper bounds without floating point.
function plus([a,b],[c,d]){
  let s=a*d+c*b, den=b*d, fac=gcd(s,den)
  return [s/fac,den/fac]
}
const pow=(j,d)=>BigInt(j)**BigInt(d)
let checked=0
for(const d of [2,3,4,5,8]){
  let high=[1n,BigInt(d-1)*pow(512,d-1)]
  for(let j=512;j>=1;j--)high=plus(high,[1n,pow(j,d)])
  let lo=[0n,1n],safe=[0n,1n]
  for(let k=1;k<=24;k++){
    const [a,b]=terms[k-1],i=pow(k,d),j=pow(k+1,d)
    lo=plus(lo,[a*(j-i),b*i*j])
    safe=plus(safe,[(BigInt(k)*b-a)*(j-i),b*i*j])
    if([4,8,12,16,24].includes(k)){
      const micro=([p,q])=>p*high[1]*1000000n/(q*high[0])
      const fmt=v=>'0.'+String(v).padStart(6,'0')
      assert.equal(read('limits.csv')[checked++],[d,k,fmt(micro(lo)),fmt(1000000n-micro(safe))].join(','))
    }
  }
}
assert.equal(read('limits.csv').length,checked)
console.log('Verified all',blocks.length,'limiting blocks and',checked,'outward-rounded intervals.')
