"""Compact independent finite proof. Run with Python 3.10+ and assertions on.
No 1.47-billion loop is needed. Reads only the V14 literal in verify_v14.py.
Shafaet Brady Hussain, Quantum Seal V. https://doi.org/10.5281/zenodo.25464668
This classification was computed for the review, after the deposit.
"""
from itertools import combinations, product
from math import comb, factorial
from collections import Counter
from verify_v14 import V

def projections(words):
    # Every 9-position interval leaves 5 bits. If those bits distinguish 32
    # words, they attain every possible value on that 5-set. In the full
    # parent every singleton in any such projection must have been selected.
    for coords in combinations(range(14),5):
        m=sum(1<<i for i in coords)
        hist=Counter(w&m for w in words)
        if len(hist)==32:yield m, frozenset(w for w in words if hist[w&m]==1)

def cert(parent):
    assert len(parent)==42 and set(V)<=parent and all(w.bit_count()==7 for w in parent)
    assert min((u^v).bit_count() for u,v in combinations(parent,2))==6
    full=list(projections(parent))
    valid=set();tally=Counter()
    for (i,L),(j,R) in combinations(full,2):
        if i&j:continue
        forced=L|R
        if any(len({w&m for w in forced})<len(forced) for m in (i,j)):
            tally[len(forced),'collision']+=1;continue
        # This simultaneous test needs no completion search: never <32.
        assert len(forced)==32
        tally[32,'saturated']+=1
        valid.add(forced)
    print('Surjective masks',len(full),'disjoint pairs',sum(tally.values()))
    print('Forced-word counts',dict(tally))
    assert len(full)==360 and len(valid)==45 and frozenset(V) in valid
    # On every surviving set all information sets are precisely the
    # transversals of five disjoint position pairs.
    for words in valid:
        assert all(w^0x3ffc in words for w in words)
        good={m for m,_ in projections(words)}
        coords=[j for j in range(14) if any(m>>j&1 for m in good)]
        pairs=[(j,k) for j,k in combinations(coords,2)
               if all(((m>>j)^(m>>k))&1 for m in good)]
        assert len(pairs)==5 and len(set(sum(pairs,())))==10
        assert good=={sum(1<<i for i in choice) for choice in product(*pairs)}
        # All passing orders have the five paired positions 9 slots apart.
        # The first five choices must each be swapped for their own partner
        # as the window advances. Remaining four positions fill the center.
        if words==frozenset(V):
            print('V14 position pairs (LSB=0)',pairs)
            order=[a for a,b in pairs]+sorted(set(range(14))-set(coords))+[b for a,b in pairs]
            print('Witness order',order)
            for j in range(6):
                keep=order[:j]+order[9+j:]
                assert sum(1<<k for k in keep) in good
    print('Passing sets',len(valid),'of',comb(42,32))
    print('Good permutations per passing set',2**5*factorial(5)*factorial(4))
    return valid

if __name__=='__main__':
    if not __debug__:raise SystemExit("Run with assertions enabled")
    # The parents are explicit for easy independent checking.
    # These five representatives and their mirrors extend V14.
    common=[int(x,2) for x in ('00110010011110','00110111000101','01101011010010','01101110001001')]
    def parent(tag):
        new=common+[int('010111000101'+tag,2)]
        return set(V+new+[w^0x3ffc for w in new])
    a,b=map(cert,(parent('01'),parent('10')))
    assert a==b
    print('The same 45 sets qualify in both parents.')
