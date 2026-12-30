"""Recheck the joint layout count directly from the full table.
Uses the separately enumerated six-label classes as data. No network.
Run labels.py first if label-results.json is absent. Python 3.10+.
"""
from pathlib import Path
import itertools as it
from collections import Counter
import json,csv,math
if not __debug__:raise SystemExit('Enable assertions')
P=Path(__file__).parent
words=[int(r['V14'],2) for r in csv.DictReader((P/'vocabulary.csv').read_text(encoding='utf-8-sig').splitlines())]
a=json.loads((P/'label-results.json').read_text())
assert a['partitions']==1
labels=a['solutions'][0]['tag']
def canread(mask):
    seen={}
    for v,l in zip(words,labels):
        if seen.setdefault(v&mask,l)!=l:return False
    return True
def mask(xs):return sum(1<<i for i in xs)
coord=range(14)
info={mask(inds) for inds in it.combinations(coord,5) if len({v&mask(inds) for v in words})==32}
assert len(info)==32
# A width-9 window can hide a substitution iff its 5-slot complement
# fails to distinguish the 32 words. Traverse all orders of exchanged
# coordinates for the 6 complements, starting at the first five slots.
def chains(L,end,A=(),B=()):
    if len(A)==5:
        yield A,B
        return
    for i in range(14):
        if i in A or not (L>>i)&1:continue
        for j in range(14):
            if j in B or not (end>>j)&1:continue
            nxt=L^(1<<i)^(1<<j)
            if nxt in info:yield from chains(nxt,end,A+(i,),B+(j,))
read={mask(T) for T in it.combinations(coord,4) if canread(mask(T))}
assert read=={0x1c01,0x1c02}
full=Counter();seen=set()
for L,R in it.permutations(sorted(info),2):
    if L&R:continue
    mid=[i for i in coord if not ((L|R)>>i)&1]
    for left,right in chains(L,R):
        for mm in it.permutations(mid):
            order=left+mm+right
            assert len(set(order))==14 and order not in seen
            seen.add(order)
            windows=[k for k in range(11) if mask(order[k:k+4]) in read]
            assert len(windows)<=1
            full[windows[0] if windows else -1]+=1
assert dict(full)=={-1:82944,0:2304,1:2304,9:2304,10:2304}
witness=(0,10,11,12,5,3,4,6,8,1,2,7,9,13)
assert witness in seen and mask(witness[:4]) in read
span=Counter()
for v,w in it.combinations(words,2):
    delta=[slot for slot,k in enumerate(witness) if ((v^w)>>k)&1]
    span[delta[-1]-delta[0]+1]+=1
assert min(span)==10
def formula(w):
    a,b,c,d=[(w>>k)&1 for k in witness[:4]]
    return b^c,a+(c^d)
assert all((formula(x)==formula(y))==(i==j) for x,i in zip(words,labels) for y,j in zip(words,labels))
counts=dict(valid=len(seen),four_adjacent=len(seen)-full[-1],prefix=full[0],block_starts=dict(sorted(full.items())),order=witness,pair_span=dict(sorted(span.items())))
print(counts)
(P/'joint-results.json').write_text(json.dumps(counts,indent=2)+'\n',encoding='utf-8')
