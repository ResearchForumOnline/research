// Count consecutive four-slot source sets in all successful V14 layouts.
// Run with node count_taps.cjs. Input is the V14 column in vocabulary.csv,
// ResearchForumOnline/research f31add462105bb637ec2f8f814cff6d6df6f0e67,
// papers/quantum-seal-v-1.0. A layout lists source bit indices in slot order.
'use strict';
const assert = require('node:assert/strict');
const {writeFileSync} = require('node:fs');
const {join} = require('node:path');
const words = [
  '00111000101101','01110001011001','01100010110101','01000101101101',
  '00001011011101','00010110111001','00101101110001','01011011100001',
  '01100100111010','00101101001110','00111110100010','00011001111010',
  '01010111001010','01001010101110','01110001100110','00000111110110',
  '11111000001010','10001110011010','10110101010010','10101000110110',
  '11100110000110','11000001011110','11010010110010','10011011000110',
  '10100100011101','11010010001101','11101001000101','11110100100001',
  '10111010010001','10011101001001','10001110100101','11000111010001'
].map(s=>parseInt(s,2));
const columns = Array.from({length:14},(_,i)=>i);
const mask = list => list.reduce((m,x)=>m|(1<<x),0);
const bits = m => columns.filter(i=>m&(1<<i));
function permute(list) {
  if(!list.length) return [[]];
  return list.flatMap(x=>permute(list.filter(y=>y!==x)).map(rest=>[x,...rest]));
}

// Each of the six windows must leave 32 distinct five-bit outputs.
// Enumerate the two ordered ends independently. All six windows cover
// every middle slot, so the 24 middle orders are unrestricted.
const info=new Set();
for(let m=0;m<16384;m++)
  if(bits(m).length===5 && new Set(words.map(w=>w&m)).size===32) info.add(m);
const A=[0,10,11,12], B=[1,10,11,12];
const M=mask(A),N=mask(B);
const tally=()=>({A:0,B:0,either:0,both:0});
function count(t,a,b) {
  t.A+=Number(a); t.B+=Number(b);
  t.either+=Number(a||b); t.both+=Number(a&&b);
}
const any=tally(), prefix=tally(), starts=Array.from({length:11},tally);
const seen=new Set(), examples={};
let examined=0,passed=0;
for(const x of info) for(const y of info) {
  if(x&y) continue;
  const middles=permute(bits(~(x|y)));
  const rights=permute(bits(y));
  for(const L of permute(bits(x))) for(const R of rights) {
    examined++;
    let success=true;
    for(let i=1;i<=4;i++) {
      const kept=mask(L.slice(0,i))|mask(R.slice(i));
      if(!info.has(kept)) {success=false; break;}
    }
    if(!success) continue;
    passed++;
    for(const mid of middles) {
      const order=[...L,...mid,...R];
      assert.equal(mask(order),16383);
      const k=order.join(',');
      assert(!seen.has(k),'Duplicate layout');
      seen.add(k);
      let a=false,b=false;
      for(let j=0;j<=10;j++) {
        const window=mask(order.slice(j,j+4));
        const ha=window===M, hb=window===N;
        count(starts[j],ha,hb);
        if(j===0) {
          count(prefix,ha,hb);
          if(ha) examples.A??=order;
          if(hb) examples.B??=order;
        }
        a ||= ha;
        b ||= hb;
      }
      count(any,a,b);
    }
  }
}
assert.equal(seen.size,92160);
assert.equal(seen.size,24*passed);
for(const t of [any,prefix,...starts]) assert.equal(t.either,t.A+t.B-t.both);
assert.deepEqual(starts[0],prefix);
for(const name of ['A','B']) assert.equal(starts.reduce((s,t)=>s+t[name],0),any[name]);
// Verify the example orders by direct pairwise physical spans as well.
const exampleMinSpan={};
for(const [name,order] of Object.entries(examples)) {
  let minimum=Infinity;
  for(const a of words) for(const b of words) if(a<b) {
    const slots=columns.filter(i=>(a^b)&(1<<order[i]));
    minimum=Math.min(minimum,slots.at(-1)-slots[0]+1);
  }
  assert.equal(minimum,10);
  exampleMinSpan[name]=minimum;
}
const report={
  convention:'Source bit 0 is least significant. Slots start at 0. Each order lists the source read at each slot. No wrap. Reversals count separately.',
  A,B,informationSets:info.size,orderedEndPairsExamined:examined,orderedEndPairsPassed:passed,
  layouts:seen.size,duplicates:24*passed-seen.size,anyFourConsecutiveSlots:any,slots0to3:prefix,
  byStart:starts.map((t,i)=>({start:i,...t})),examplesForSlots0to3:examples,exampleMinSpan
};
writeFileSync(join(__dirname,'tap_counts.json'),JSON.stringify(report,null,2)+'\n','utf8');
console.log(JSON.stringify(report));

