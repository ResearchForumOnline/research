"""Test every 32-subset of each of the two specified V14 parents, without mirror restriction.
No untrusted input, no external data. Python 3.10+. See verify_v14.py for source data.
"""
from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb
import contextlib,io,json
from pathlib import Path
from verify_v14 import check_extension,V,MASK

def shifts(start,finish,valid):
    # We remove a single retained bit from start and insert one from finish at
    # each slide. Count ALL paths even when different paths reach the same mask.
    path={start:(1,[],[])}
    for step in range(5):
        nxt={}
        for m,(count,drop,add) in path.items():
            for i in range(14):
                if not (start&m&(1<<i)):continue
                for j in range(14):
                    if not (finish&~m&(1<<j)):continue
                    b=m^(1<<i)^(1<<j)
                    if b in valid:nxt[b]=(nxt.get(b,(0,))[0]+count,drop+[i],add+[j])
        path=nxt
    if finish not in path:return 0,None
    ways,drop,add=path[finish]
    mid=sorted(set(range(14))-set(drop)-set(add))
    return ways,add+mid+drop
def count(parent):
    parent=sorted(parent)
    assert len(parent)==len(set(parent))==42
    candidates=defaultdict(list)
    full=0
    for pos in combinations(range(14),5):
        mask=sum(1<<j for j in pos)
        groups=defaultdict(list)
        for i,w in enumerate(parent):groups[w&mask].append(1<<i)
        if len(groups)<32:continue
        full+=1
        assert (mask&3).bit_count()==1
        assert Counter(map(len,groups.values()))=={1:22,2:10}
        for chosen in product(*groups.values()):
            candidates[sum(chosen)].append(mask)
    print("32-subsets",comb(42,32),"surjective masks",full,"mask / subset incidences",sum(map(len,candidates.values())))
    print("Number of candidate subsets",len(candidates),"projection multiplicities",dict(sorted(Counter(map(len,candidates.values())).items())))
    endpoints=0; winners={}
    for subset,valid in candidates.items():
        if len(valid)<2:continue
        pairs=[(s,t) for s,t in combinations(valid,2) if s&t==0]
        if not pairs:continue
        endpoints+=1
        if len(valid)<6:continue
        example=None;paths=0
        for s,t in pairs:
            n,order=shifts(s,t,set(valid))
            if n:example=order
            paths+=n
        if not paths:continue
        words=frozenset(w for i,w in enumerate(parent) if subset&(1<<i))
        assert len(words)==32
        assert sorted(example)==list(range(14))
        for j in range(6):
            mask=sum(1<<c for c in example[:j]+example[j+9:])
            assert len({x&mask for x in words})==32
        # Choose either direction of the ordered path and arbitrarily permute
        # the four positions covered by every nine-position window.
        winners[words]=(example,paths*2*24)
    print("Subsets with disjoint endpoints",endpoints,"passing",len(winners))
    print("Mirror closed winners",sum(all(w^MASK in words for w in words) for words in winners))
    print("Number of orders per winner",Counter(n for order,n in winners.values()))
    print("Witness (LSB=0) for V14 and total orders",winners[frozenset(V)])
    return winners

if __name__=='__main__':
    if not __debug__:raise SystemExit("Enable assertions")
    with contextlib.redirect_stdout(io.StringIO()):
        p,q=check_extension()
    a,b=map(count,(p,q))
    print("Common winners",len(a.keys()&b.keys()))
    assert len(a)==45 and all(n==92160 for _,n in a.values())
    assert {key:v[1] for key,v in a.items()}=={key:v[1] for key,v in b.items()}
    data=[dict(words=[format(w,'014b') for w in sorted(ws)],order=order,orders=n) for ws,(order,n) in a.items()]
    Path('all_winners.json').write_text(json.dumps(data,indent=1))
