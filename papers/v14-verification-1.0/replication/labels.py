"""Enumerate unlabelled minimum partitions for the fixed V14 score.
Python 3.10+. Read the primary V14 vocabulary in the same folder.
Data by Shafaet Brady Hussain, CC BY 4.0, DOI 10.5281/zenodo.25464668.
"""
import csv,itertools,json
from pathlib import Path
from collections import defaultdict,Counter
if not __debug__:raise SystemExit("Please enable assertions")
base=Path(__file__).parent
rows=list(csv.DictReader((base/'vocabulary.csv').read_text('utf-8-sig').splitlines()))
W=[int(r['V14'],2) for r in rows]
assert len(W)==len(set(W))==32
sym='−0 −-0 0 +.0 +0 ++0'.split()
states=[(sym.index(r['phase_1']),sym.index(r['phase_2'])) for r in rows]
def s(i,j):
    return sum((x==y)-(x^1==y) for x,y in zip(states[i],states[j]))
# An edge forbids assigning the same first-word message to two payloads.
by=defaultdict(list)
I=range(32)
for i,j in itertools.product(I,I):by[W[i]^W[j]].append((i,s(i,j)))
nb=[set() for i in I]
for obs in by.values():
    for (i,a),(j,b) in itertools.combinations(obs,2):
        if a!=b:nb[i].add(j);nb[j].add(i)
def compact(x):
    a,b,c,d=((x>>k)&1 for k in (0,10,11,12))
    return b^c,a+(c^d)
def canonical(seq):
    k={}
    return tuple(k.setdefault(e,len(k)) for e in seq)
def valid(seq):
    return all(seq[i]!=seq[j] for i in I for j in nb[i])
form=[compact(w) for w in W]
assert valid(form) and len(set(form))==6
C=next(group for group in itertools.combinations(I,6) if all(j in nb[i] for i,j in itertools.combinations(group,2)))
# Fixing the distinct colours on a clique removes exactly the 6! label symmetries.
def all_solutions(choice):
    if len(choice)==32:
        yield canonical(choice[i] for i in I)
        return
    free={i:set(range(6))-{choice[j] for j in nb[i] if j in choice} for i in I if i not in choice}
    i=min(free,key=lambda k:(len(free[k]),k))
    for c in sorted(free[i]):
        choice[i]=c
        yield from all_solutions(choice)
        del choice[i]
parts=list(all_solutions(dict(zip(C,range(6)))))
assert len(parts)==len(set(parts)) and canonical(form) in parts
# A partition factors through taps T iff inputs equal on T receive the same tag.
def factor(part,mask):
    d={}
    return all(d.setdefault(w&mask,k)==k for w,k in zip(W,part))
out=[]
for part in parts:
    assert valid(part)
    for n in range(1,15):
        possible=[list(bits) for bits in itertools.combinations(range(14),n) if factor(part,sum(1<<j for j in bits))]
        if possible:break
    out.append(dict(tag=part,sorted_sizes=sorted(Counter(part).values()),minimum_taps=n,supports=possible))
res=dict(clique=C,ordered_inputs=1024,differences=len(by),edges=sum(map(len,nb))//2,compact=canonical(form),partitions=len(out),named_encoders=len(out)*720,solutions=out)
print(res['clique'],len(parts),res['named_encoders'],Counter((e['minimum_taps'],len(e['supports'])) for e in out),out[0])
print("Number of optimal tags per 4-position mask:",Counter(tuple(x) for e in out for x in e['supports'] if len(x)==4))
(base/'label-results.json').write_text(json.dumps(res,indent=1)+'\n',encoding='utf-8')
