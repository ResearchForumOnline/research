"""Coordinate-permutation witnesses for every successful subset. Python 3.10+.
Input definitions and attribution are in verify_v14.py.
Bit positions numbered from the right, starting at 0.
"""
from itertools import combinations, permutations
from math import comb
import contextlib, io, json
from pathlib import Path
from verify_v14 import V, MASK, check_extension, orbit
from verify_selection import audit

def permute(word, image):
    return sum(((word>>i)&1)<<q for i,q in enumerate(image))

def normalize(w):
    return min(orbit(w))

def main():
    with contextlib.redirect_stdout(io.StringIO()):
        p,q=map(set,check_extension())
        winners=audit(p)
        assert winners==audit(q)
    common=p&q
    pivot=next(iter(p-common))&MASK
    pivot=min(pivot,pivot^MASK)
    assert len(common)==40 and len(p^q)==4 and pivot==int("01011100010100",2)
    reps=V[:8]+[0b00110111000101,0b01101110001001]
    groups=[frozenset(orbit(w)+orbit(w^pivot^3)) for w in reps]
    assert len(groups)==10 and set.union(*map(set,groups))==common
    assert winners=={frozenset().union(*t) for t in combinations(groups,8)}
    left=[i for i in range(2,14) if (pivot>>i)&1]
    right=[i for i in range(2,14) if i not in left]
    def column_sets(block):
        subsets=[frozenset(i for i in block if (w>>i)&1) for w in reps]
        ref={a:k for k,s in enumerate(subsets) for a in [s,frozenset(block)-s]}
        assert len(ref)==20 and all(len(s)==3 for s in subsets)
        for t in permutations(block):
            f=dict(zip(block,t))
            inds=tuple(ref[frozenset(f[u] for u in s)] for s in subsets)
            yield inds,f
    # Every permutation that preserves the two blocks must induce the same
    # permutation of unordered 3+3 cuts in both blocks. Verify full words too.
    right_lookup=dict(column_sets(right))
    assert len(right_lookup)==720
    maps={}
    automorphisms=0
    for inds,f in column_sets(left):
        if inds not in right_lookup:continue
        rowmap={0:0,1:1,**f,**right_lookup[inds]}
        image=[rowmap[i] for i in range(14)]
        if {permute(w,image) for w in common}!=common:continue
        assert {permute(w,image) for w in p}==p and {permute(w,image) for w in q}==q
        automorphisms+=1
        target=frozenset(permute(w,image) for w in V)
        assert target in winners
        maps.setdefault(target,[]).append(image)
    print("Common four-word groups",len(groups))
    print("Preserving both pivot halves and both tags",automorphisms)
    print("Distinct images of V14 using just that subgroup",len(maps))
    print("Multiplicities",sorted(set(map(len,maps.values()))))
    print("Number of possible paired selections per parent",comb(21,16))
    print("Both parents combined, with repeats removed",2*comb(21,16)-comb(20,16))
    print("Selections within the 10-group construction",comb(10,8))
    records=[]
    for w,imgs in maps.items():
        omitted=[i for i,group in enumerate(groups,1) if not (w&group)]
        records.append(dict(omitted_groups=omitted,image=imgs[0],num_maps=len(imgs)))
    data=dict(bit_indexing="LSB=0. Move bit i to position image[i].",groups=[[format(x,'014b') for x in sorted(g)] for g in groups],images=sorted(records,key=lambda d:d['omitted_groups']))
    Path("permutations.json").write_text(json.dumps(data,indent=2))
    assert set(maps)==winners
if __name__=='__main__':
    if not __debug__:raise SystemExit("Run with assertions enabled")
    main()
