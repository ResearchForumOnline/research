// Node.js 20+. Check the published tables with integer arithmetic and a different loop order.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read=name=>readFileSync(new URL(name,import.meta.url),'utf8').trim().split(/\r?\n/).slice(1)
const key=(d,n)=>d+','+n
const grids=new Map(read('grids.csv').map(l=>[l.split(',').slice(0,2).join(','),l]))
const coefficients=new Map(read('fibres.csv').map(l=>[l.split(',').slice(0,3).join(','),BigInt(l.split(',')[3])]))
let checked=0,entries=0
function gcd(a,b){while(b)[a,b]=[b,a%b];return a}
const mu=new Int32Array(2049).fill(1)
for (let i=2;i<=2048;i++){
  let prime=true
  for(let j=2;j*j<=i;j++)if(i%j===0){prime=false;break}
  if(prime){
    for(let j=i;j<=2048;j+=i)mu[j]*=-1
    for(let j=i*i;j<=2048;j+=i*i)mu[j]=0
  }
}
function primitive(n,d){
  let a=0n
  for(let i=1;i<=n;i++)a+=BigInt(mu[i])*BigInt(Math.floor(n/i))**BigInt(d)
  return a
}
for(let n=8;n<=2048;n*=2){
  const multiplicities=new Uint16Array(n*n+1), freq=[0], stages=[]
  for(let l=1;l<=n;l++){
    // Append a row to a single running product table.
    for(let q=1;q<=n;q++){
      let val=q*l, k=multiplicities[val]++
      if(k>0)freq[k]--
      freq[k+1]=(freq[k+1]??0)+1
    }
    const hi=Math.floor(n/l),lo=Math.floor(n/(l+1))
    if(hi!==lo)stages.push([hi,lo,freq.slice()])
  }
  for(let d of [2,3,4,5,8]){
    let hist=[]
    for(const [hi,lo,frequencies] of stages){
      const weight=primitive(hi,d)-primitive(lo,d)
      for(let j=1;j<frequencies.length;j++)hist[j]=(hist[j]??0n)+BigInt(frequencies[j])*weight
    }
    let pts=0n,outputs=0n,pairs=0n
    for(let j=1;j<hist.length;j++){
      if(!hist[j])continue
      assert.equal(hist[j],coefficients.get([d,n,j].join(',')))
      entries++
      pts+=hist[j]*BigInt(j); outputs+=hist[j]; pairs+=hist[j]*BigInt(j*(j-1)/2)
    }
    assert.equal(pts,BigInt(n)**BigInt(d+1))
    assert.equal([d,n,pts,outputs,hist[1],pts-hist[1],pairs,hist.length-1].join(','),grids.get(key(d,n)))
    checked++
  }
}
assert.equal(entries,coefficients.size);assert.equal(checked,grids.size)
// Independent limit calculation for the first 12 blocks by exact periodic counting.
// The common multiple aligns all divisibility tests and the endpoints of q/n intervals.
let period=1
for(const line of read('blocks.csv').slice(0,12)){
 const [str,number]=line.split(','), L=+str
 period=period*L/gcd(period,L)
 // For each g and each alternative s we need n*min(1,s/g) to be a multiple
 // of the common period. Multiplying n by g makes every cutoff align.
 let num=0n,den=1n
 for(let g=1;g<=L;g++){
   const n=period*g
   let seen=0
   for(let q=1;q<=n;q++){
     for(let s=1;s<=L;s++){
       if(s!==g && (q*g)%s===0 && q*g<=n*s){seen++;break}
     }
   }
   num=num*BigInt(n)+BigInt(seen)*den
   den*=BigInt(n)
 }
 const [p,r='1']=number.split('/')
 assert.equal(num*BigInt(r),den*BigInt(p))
}
console.log('Verified',checked,'grids,',entries,'histogram rows and 12 limit blocks.')
