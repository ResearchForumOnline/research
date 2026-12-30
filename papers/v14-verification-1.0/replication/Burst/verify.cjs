// V14 Internal verification. Plain Node.js, no packages or network.
// Numeric input from the primary sources pinned in REVIEW.md.
// A coordinate order always lists ORIGINAL indices in PHYSICAL sequence.
'use strict';
const {writeFileSync} = require('node:fs');
const {join} = require('node:path');
const {deepStrictEqual:eq, ok} = require('node:assert/strict');

const rowText = [
  '001110001011','011100010110','011000101101','010001011011','000010110111',
  '000101101110','001011011100','010110111000','001101110001','011011100010'
];
const pivot = 0b010111000101;
const wordText = [
  '00111000101101','01110001011001','01100010110101','01000101101101',
  '00001011011101','00010110111001','00101101110001','01011011100001',
  '01100100111010','00101101001110','00111110100010','00011001111010',
  '01010111001010','01001010101110','01110001100110','00000111110110',
  '11111000001010','10001110011010','10110101010010','10101000110110',
  '11100110000110','11000001011110','11010010110010','10011011000110',
  '10100100011101','11010010001101','11101001000101','11110100100001',
  '10111010010001','10011101001001','10001110100101','11000111010001'
];
const range = n => Array.from({length:n}, (_,i) => i);
const coords = range(14), universe = 1 << 14;
const orders = {
  ordinaryLSB: coords,
  printedMSB: coords.slice().reverse(),
  preprint: [0,2,5,7,9,3,4,6,8,1,10,13,11,12],
  earlierWiring: [1,10,13,11,12,3,4,6,8,0,2,5,7,9]
};
const rows = rowText.map(s => parseInt(s,2));
const V = wordText.map(s => parseInt(s,2));
const mirror = x => x ^ (4095<<2);
const couple = (r,t) => [(r<<2)+t, mirror((r<<2)+t)];
const groups = rows.map(r => [...couple(r,1),...couple(r^pivot,2)]);
const H = groups.flat();
const parents = [1,2].map(t => H.concat(couple(pivot,t)));
const key = a => a.slice().sort((x,y)=>x-y).join('.');
const byKey = a => a.split('.').map(Number);
const one = i => 1 << i;
const bits = S => S.reduce((m,i)=>m|one(i),0);
const positions = m => coords.filter(i=>one(i)&m);
const pop = new Uint8Array(universe);
for (let i=1;i<universe;i++) pop[i] = pop[i>>1]+(i&1);
const bags = (obj,label) => { obj[label]=(obj[label]||0)+1; };
const allPairs = a => a.flatMap((x,i)=>a.slice(i+1).map(y=>[x,y]));
const fiveSets = range(universe).filter(x=>pop[x]===5);
const expected = new Map(allPairs(range(10)).map(([i,j])=>[
  key(groups.filter((_,k)=>k!==i && k!==j).flat()), [i+1,j+1]
]));
const choose = (n,k) => {
  let ans=1;
  for(let i=1;i<=k;i++) ans=ans*(n-i+1)/i;
  return ans;
};

function inspectBook(P) {
  eq(new Set(P).size,P.length);
  ok(P.every(x=>pop[x]===7 && P.includes(mirror(x))));
  const distances = {};
  for(const [a,b] of allPairs(P)) bags(distances,pop[a^b]);
  eq(Math.min(...Object.keys(distances)),6);
  return distances;
}
function extensions() {
  // Exhaust the full 14-bit alphabet first, without a tag restriction.
  const allowed = range(universe).filter(x=>pop[x]===7 && V.every(y=>pop[x^y]>=6));
  const orbits = allowed.filter(x=>x<mirror(x) && allowed.includes(mirror(x)));
  const completed = [];
  for(let m=0;m<2**orbits.length;m++) {
    const T=orbits.filter((_,i)=>m&one(i));
    if(T.length!==5) continue;
    const extra=T.flatMap(x=>[x,mirror(x)]);
    if(allPairs(extra).every(([x,y])=>pop[x^y]>=6)) completed.push(key(V.concat(extra)));
  }
  eq([allowed.length,orbits.length],[36,6]);
  eq(completed.sort(),parents.map(key).sort());
  return {weight7Alphabet:choose(14,7),compatibleOutsideV:allowed.length,
    mirrorOrbitRepresentatives:orbits.map(x=>x.toString(2).padStart(14,'0')),extensions:completed.length};
}

function physical(P,order) {
  eq(key(order),key(coords));
  const histogram={}, distance={}, retainedCounts=[];
  let minimum=Infinity, witness;
  for(const [a,b] of allPairs(range(P.length))) {
    const places=coords.filter(k=>(P[a]^P[b])&one(order[k]));
    const span=places.at(-1)-places[0]+1;
    bags(histogram,span);
    bags(distance,places.length);
    if(span<minimum) {
      minimum=span;
      witness={labels:[a,b],words:[a,b].map(i=>P[i].toString(2).padStart(14,'0')),
        changedSlots:places,originalCoordinates:places.map(k=>order[k])};
    }
  }
  // Independent, literal bit-string projection check of the six windows.
  for(let left=0;left<6;left++) {
    const rest=order.slice(0,left).concat(order.slice(left+9));
    retainedCounts.push(new Set(P.map(x=>rest.map(i=>(x>>i)&1).join(''))).size);
  }
  eq(minimum>9,retainedCounts.every(n=>n===32));
  return {order,guarantee:minimum-1,firstMiss:minimum,histogram,distance,retainedCounts,witness};
}

// Assign a 5-bit label to each projected word, in increasing order of bit index.
function projections(P) {
  const valid=[],hist={};
  for(const mask of fiveSets) {
    const columns=positions(mask);
    const labels=P.map(x=>columns.reduce((k,i)=>2*k+((x>>i)&1),0));
    const fibers=range(32).map(()=>[]);
    labels.forEach((k,i)=>fibers[k].push(i));
    const filled=fibers.filter(f=>f.length>0).length;
    bags(hist,filled);
    if(filled===32) {
      eq(fibers.filter(f=>f.length===1).length,22);
      eq(fibers.filter(f=>f.length===2).length,10);
      valid.push({mask,labels,fibers});
    }
  }
  return {valid,hist};
}

// Every word is an edge of a bipartite multigraph, tagged by its word index.
// A size-32 common transversal is precisely a perfect matching.
// Connected components have degree at most two. An odd order component
// obstructs a matching. Even paths force a single choice. Even cycles give two.
function matchingGraph(A,B) {
  const incidence=A.fibers.concat(B.fibers);
  const visited=new Uint8Array(64);
  const components=[];
  const mate=(v,e)=>v<32?32+B.labels[e]:A.labels[e];
  for(const degree of [1,2]) for(let s=0;s<64;s++) {
    if(visited[s] || incidence[s].length!==degree) continue;
    const edges=[];
    let v=s,prev=-1;
    while(!visited[v]) {
      visited[v]=1;
      const e=incidence[v].find(i=>i!==prev);
      if(e===undefined) break;
      edges.push(e);
      prev=e;
      v=mate(v,e);
    }
    const cycle=(degree===2);
    if(cycle) eq(v,s);
    const size=edges.length+(cycle?0:1);
    components.push({edges,size,cycle});
  }
  eq(components.reduce((n,c)=>n+c.size,0),64);
  eq(components.reduce((n,c)=>n+c.edges.length,0),42);
  const shapes={};
  for(const c of components) bags(shapes,(c.cycle?'C':'P')+c.size);
  const shape=Object.keys(shapes).sort().map(n=>n+'x'+shapes[n]).join(' ');
  let selected=components.some(c=>c.size%2)?[]:[[]];
  for(const c of components) {
    const halves=[c.edges.filter((_,i)=>i%2===0)];
    if(c.cycle) halves.push(c.edges.filter((_,i)=>i%2===1));
    selected=selected.flatMap(part=>halves.map(half=>part.concat(half)));
  }
  return {shape,selected};
}

function classify(P) {
  const {valid,hist}=projections(P);
  const shapes={},forced={},multiplicity={},solved=new Map();
  let disjoint=0,successful=0;
  for (const [A,B] of allPairs(valid)) {
    if(A.mask&B.mask) continue;
    disjoint++;
    const {shape,selected}=matchingGraph(A,B);
    bags(shapes,shape);
    bags(multiplicity,selected.length);
    if(selected.length) successful++;
    for(const labels of selected) {
      eq(labels.length,32);
      for(const side of [A,B]) eq(new Set(labels.map(i=>side.labels[i])).size,32);
      const k=key(labels.map(i=>P[i]));
      solved.set(k,(solved.get(k)||0)+1);
    }
    // Diagnostic only, after solving the graph. Reconcile the paper's Table 2.
    const degreeOne=new Set(A.fibers.concat(B.fibers).filter(f=>f.length===1).flat());
    const collision=[A,B].some(r=>new Set([...degreeOne].map(i=>r.labels[i])).size<degreeOne.size);
    bags(forced,degreeOne.size+(collision?' collision':' injective'));
    eq(!collision,selected.length>0);
  }
  eq([valid.length,disjoint,successful,solved.size],[360,5220,720,45]);
  eq(new Set(solved.keys()),new Set(expected.keys()));
  eq(new Set(solved.values()),new Set([16]));
  eq(forced,{'30 collision':4320,'32 injective':720,'38 collision':180});
  return {solved,valid,report:{fiveSets:fiveSets.length,projectedPatternCounts:hist,
    surjective:valid.length,disjointSurjectivePairs:disjoint,componentCensus:shapes,
    perfectMatchingsPerGraph:multiplicity,diagnosticTable2:forced,successfulPairs:successful,
    solutions:solved.size,endPairsPerSolution:[...new Set(solved.values())]}};
}

// Audit the separate incidence statistic. A set is identified by its TEN
// missing indices, stored exactly as a 42-bit integer using arithmetic.
function incidences(P,valid,solved) {
  const seen=new Map();
  for(const f of valid) {
    let omissions=[0];
    for(const t of f.fibers) if(t.length===2) {
      const a=2**t[0],b=2**t[1];
      omissions=omissions.flatMap(x=>[x+a,x+b]);
    }
    for(const k of omissions) seen.set(k,(seen.get(k)||0)+1);
  }
  const counts={},large=new Set();
  let total=0;
  for(const [k,n] of seen) {
    bags(counts,n);
    total+=n;
    if(n>=6) large.add(key(P.filter((_,i)=>Math.floor(k/2**i)%2===0)));
  }
  eq([seen.size,total],[176445,368640]);
  eq(counts,{'2':169200,'4':7200,'32':45});
  eq(large,new Set(solved.keys()));
  return {incidences:total,uniqueSets:seen.size,byInformationSetCount:counts};
}

function perms(a) {
  if(!a.length) return [[]];
  return a.flatMap((x,i)=>perms(a.slice(0,i).concat(a.slice(i+1))).map(p=>[x,...p]));
}
const arrangements=new Map();
function byMask(m) {
  if(!arrangements.has(m)) arrangements.set(m,perms(positions(m)));
  return arrangements.get(m);
}
function orderCheck(k) {
  const C=byKey(k);
  ok(C.every(w=>C.includes(mirror(w))));
  const diffs=[...new Set(allPairs(C).map(([x,y])=>x^y))];
  // An information set must hit the difference support of EVERY word pair.
  const information=fiveSets.filter(m=>diffs.every(d=>m&d));
  const lookup=new Uint8Array(universe);
  information.forEach(m=>{lookup[m]=1;});
  let examined=0,good=0,endsets=0,witness=null;
  for(const left of information) for(const right of information) {
    if(left&right) continue;
    endsets++;
    const middle=coords.filter(i=>!(one(i)&(left|right)));
    for(const L of byMask(left)) for(const R of byMask(right)) {
      examined++;
      // From right-only to left-only. This explores every endpoint order
      // without presupposing any paired-coordinate structure.
      let exposed=right,passes=true;
      for(let j=0;j<5;j++) {
        exposed ^= one(L[j]) | one(R[j]);
        if(!lookup[exposed]) { passes=false; break; }
      }
      if(passes) {
        good++;
        witness ??= [...L,...middle,...R];
      }
    }
  }
  eq([information.length,endsets,examined,good],[32,32,460800,3840]);
  const labelled=good*perms(range(4)).length;
  eq(labelled,92160);
  const guard=physical(C,witness);
  eq(guard.guarantee,9);

  // Derive the pairs afterwards, from the nonedges of co-occurrence.
  const used=information.reduce((m,i)=>m|i,0);
  const pairs=allPairs(positions(used)).filter(([a,b])=>{
    const mask=one(a)|one(b);
    return information.every(i=>(i&mask)!==mask);
  });
  eq([pop[used],pairs.length,new Set(pairs.flat()).size],[10,5,10]);
  let product=[0];
  for(const [a,b] of pairs) product=product.flatMap(m=>[m|one(a),m|one(b)]);
  eq(new Set(product),new Set(information));
  return {omit:expected.get(k),pairs,middle:coords.filter(i=>!(one(i)&used)),
    witness,ordinaryGuarantee:physical(C,coords).guarantee,informationSets:information.length,
    orientedEndSets:endsets,orderedEndsExamined:examined,orderedEndsPassed:good,labelledOrders:labelled};
}

function symmetry(solved) {
  // Direct enumeration of all independent permutations within each
  // half of the pivot. The two tags are fixed separately.
  const A=positions(pivot<<2),B=coords.slice(2).filter(i=>!((pivot<<2)&one(i)));
  eq([A.length,B.length],[6,6]);
  function halfMaps(S) {
    return perms(S).map(image=>({
      image,
      parts:H.map(w=>S.reduce((acc,i,j)=>acc|(((w>>i)&1)<<image[j]),0))
    }));
  }
  const HH=new Set(H),left=halfMaps(A),right=halfMaps(B);
  let total=0,accepted=0;
  const orbit=new Map(),witnesses=new Map();
  for(const f of left) for(const g of right) {
    total++;
    if(!H.every((w,i)=>HH.has(f.parts[i]|g.parts[i]|(w&3)))) continue;
    accepted++;
    const perm=coords.slice();
    A.forEach((i,j)=>{perm[i]=f.image[j];});
    B.forEach((i,j)=>{perm[i]=g.image[j];});
    eq(key(perm),key(coords));
    const move=w=>positions(w).reduce((x,i)=>x|one(perm[i]),0);
    for(const P of parents) eq(key(P.map(move)),key(P));
    const image=key(V.map(move));
    orbit.set(image,(orbit.get(image)||0)+1);
    if(!witnesses.has(image)) witnesses.set(image,perm);
  }
  eq([total,accepted,orbit.size],[518400,360,45]);
  eq(new Set(orbit.keys()),new Set(solved.keys()));
  eq(new Set(orbit.values()),new Set([8]));
  return {witnesses,report:{pivotOnes:A,pivotZeros:B,permutationsTested:total,
    preservingH:accepted,imagesOfV:orbit.size,mapsPerImage:[...new Set(orbit.values())]}};
}

// Direct fault injection on V only. Each pattern is applied to every label.
function inject(order,reference) {
  const valid=new Set(V);
  let count=0,miss=0,firstMiss=Infinity;
  const attempts={},misses={};
  for(let pattern=1;pattern<universe;pattern++) {
    const where=positions(pattern);
    const span=where.at(-1)-where[0]+1;
    const diff=bits(where.map(slot=>order[slot]));
    for(const word of V) {
      bags(attempts,span);
      count++;
      if(valid.has(word^diff)) {
        bags(misses,span);
        miss++;
        firstMiss=Math.min(firstMiss,span);
      }
    }
  }
  eq([count,miss,firstMiss],[32*16383,32*31,reference.firstMiss]);
  for(let b=1;b<=14;b++) eq(misses[b]||0,2*(reference.histogram[b]||0));
  const through9=dict=>range(9).reduce((n,k)=>n+(dict[k+1]||0),0);
  return {count,miss,firstMiss,attemptsThrough9:through9(attempts),
    missesThrough9:through9(misses),missesBySpan:misses};
}

// For an aligned 4-lane frame, minimum spans can also be checked by scanning
// every possible single-lane difference. Multiple lanes cannot reduce span.
function interleaved(P,order) {
  let minimum=Infinity,example;
  for(const [i,j] of allPairs(range(P.length))) for(const lane of range(4)) {
    const slots=coords.filter(t=>(P[i]^P[j])&one(order[t])).map(t=>4*t+lane);
    const span=slots.at(-1)-slots[0]+1;
    if(span<minimum) {minimum=span; example={lane,labels:[i,j],changedSlots:slots};}
  }
  return {guarantee:minimum-1,firstMiss:minimum,example};
}

eq(choose(42,32),1471442973);
eq(choose(21,16),20349);
eq(new Set(H).size,40);
eq(key(V),key(groups.slice(0,8).flat()));
eq(V.map(mirror),V.slice().reverse());
ok([...rows,pivot].every(r=>pop[r]===6));
ok(allPairs([...rows,pivot]).every(([a,b])=>pop[a^b]===6));
const tripleWeights={};
for(const [a,b] of allPairs(rows)) bags(tripleWeights,pop[a^b^pivot]);
eq(Object.keys(tripleWeights),['4','8']);
const layouts=Object.fromEntries(Object.entries(orders).map(([name,o])=>[name,physical(V,o)]));
eq(Object.values(layouts).map(t=>t.guarantee),[5,5,9,9]);
const fourLanes=Object.fromEntries(Object.entries(orders).map(([name,o])=>[name,interleaved(V,o)]));
eq(Object.values(fourLanes).map(t=>t.guarantee),[20,20,36,36]);
const injection=Object.fromEntries(Object.entries(orders).map(([name,o])=>[name,inject(o,layouts[name])]));
const indexErrors={
  readAsMSB:physical(V,orders.preprint.map(i=>13-i)),
  appliedAsDestination:physical(V,coords.map(i=>orders.preprint.indexOf(i)))
};
eq(V[6]^V[9],63);
const report={
  universe:{perParent:choose(42,32),mirrorClosed:choose(21,16),commonWords:H.length},
  Vdistances:inspectBook(V),tripleWeights,extensions:extensions(),layouts,injection,indexErrors,fourLanes,parents:{}
};
const found=parents.map((P,i)=>{
  const name=['01','10'][i];
  const distances=inspectBook(P);
  const {valid,solved,report:graph}=classify(P);
  const singleEnd=incidences(P,valid,solved);
  report.parents[name]={distances,graph,singleEnd};
  return solved;
});
eq(found[0],found[1]);
const {report:sym,witnesses}=symmetry(found[0]);
report.symmetry=sym;
const solutions=[...found[0].keys()].map(k=>({
  ...orderCheck(k),oldToNew:witnesses.get(k)
})).sort((a,b)=>a.omit[0]-b.omit[0]||a.omit[1]-b.omit[1]);
const chosen=solutions.find(t=>key(t.omit)==='9.10');
eq(chosen.pairs,[[0,1],[2,10],[5,13],[7,11],[9,12]]);
const ordinaryByGuarantee={};
for(const solution of solutions) bags(ordinaryByGuarantee,solution.ordinaryGuarantee);
report.solutionChecks={count:solutions.length,ordinaryByGuarantee,
 orderedEndsExamined:solutions.reduce((n,s)=>n+s.orderedEndsExamined,0),
 totalSelectionOrderPairs:solutions.reduce((n,s)=>n+s.labelledOrders,0),originalV:chosen};
for(const [file,data] of [['results.json',report],['solutions.json',solutions]]) {
  writeFileSync(join(__dirname,file),JSON.stringify(data,null,2)+'\n','utf8');
}
console.log('PASS. Identical 45 solutions per parent. 92,160 labelled orders per solution.');
console.log('Ordinary guarantee 5. Both published permutations guarantee 9. First miss at span 10.');
console.log('Independent 360-element subgroup scan passed. See results.json and solutions.json.');

