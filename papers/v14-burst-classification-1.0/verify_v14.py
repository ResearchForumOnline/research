"""Check the published V14 alphabet and the extra counting results in the audit.
Python 3.10+ standard library. Run python verify_v14.py.
The V14 sequences, in rank order, come from Shafaet Brady Hussain, Quantum Seal V
(2026), https://doi.org/10.5281/zenodo.25464668, CC BY 4.0,
https://creativecommons.org/licenses/by/4.0/ . This script extracts the V14 column.
The 42-word construction appears in Brouwer et al. (1990), section III,
https://doi.org/10.1109/18.59932. This script does not reprove their global bound.
"""
from collections import Counter
from itertools import combinations, product
from math import comb

WORDS = """
00111000101101 01110001011001 01100010110101 01000101101101
00001011011101 00010110111001 00101101110001 01011011100001
01100100111010 00101101001110 00111110100010 00011001111010
01010111001010 01001010101110 01110001100110 00000111110110
11111000001010 10001110011010 10110101010010 10101000110110
11100110000110 11000001011110 11010010110010 10011011000110
10100100011101 11010010001101 11101001000101 11110100100001
10111010010001 10011101001001 10001110100101 11000111010001
"""
V = [int(s,2) for s in WORDS.split()]
MASK = 0x3ffc

def distances(C):
    return Counter((x ^ y).bit_count() for x in C for y in C if x != y)

def candidates(C):
    return [x for x in range(2**14) if x.bit_count()==7 and
            all((x^y).bit_count()>=6 for y in C)]

def orbit(x):
    return (x, x ^ MASK)

def check_extension():
    assert len(V)==len(set(V))==32 and all(w.bit_count()==7 for w in V)
    assert all(V[31-i]==V[i]^MASK for i in range(32))
    dist=distances(V)
    assert min(dist)==6 and dist[6]==672
    print("Directed distance counts",dict(sorted(dist.items())))
    print("Detected patterns of weights 1 through 5",32*sum(comb(14,k) for k in range(1,6)))
    print("All six-flip patterns",32*comb(14,6))
    can=candidates(V)
    reps=[w for w in can if w<(w^MASK) and (w^MASK) in can]
    print("Individually compatible words, complete mirror pairs",len(can),len(reps))
    print("Pair representatives", [format(w,"014b") for w in reps])
    bycount=Counter()
    maximal=[]
    for k in range(len(reps)+1):
        for subset in combinations(reps,k):
            C=V+[w for rep in subset for w in orbit(rep)]
            if min(distances(C))<6:continue
            bycount[k]+=1
            if len(C)==42:maximal.append(C)
    print("Number of admissible additions by extra pair count",dict(sorted(bycount.items())))
    assert len(maximal)==2 and max(bycount)==5
    for i,C in enumerate(maximal,1):
        print("Completion",i,"extra words",*[format(w,"014b") for w in C[32:]])
        print("Complete size",len(C),"minimum distance",min(distances(C)))
        # Check a normalized order-12 Hadamard and its second tagged group.
        # Flip the two tag coordinates where necessary. For the 11-pair group
        # the exceptional row has no partner except under the 12-bit mirror.
        groups={tag:{w>>2 for w in C if w<2**13 and w%4==tag} for tag in (1,2)}
        big,small=sorted(groups.values(),key=len,reverse=True)
        assert (len(big),len(small))==(11,10)
        assert all((a^b).bit_count()==6 for a,b in combinations(big|{0},2))
        rows=[r for r in big if {r^a for a in big if r!=a}==small]
        print("Hadamard construction verified, pivot", [format(x,"012b") for x in rows])
        assert rows
        # Explicitly compare every 16-orbit subset in this completion.
        reps42=sorted(w for w in C if w<2**13)
        cost={(x,y):2*sum((a^b).bit_count()==6 for a,b in product(orbit(x),orbit(y)))
              for x,y in combinations(reps42,2)}
        counts=Counter()
        for subset in combinations(reps42,16):
            miss=sum(cost[pair] for pair in combinations(subset,2))
            counts[miss]+=1
        print("Directed six-flip misses over subsets of this completion",dict(sorted(counts.items())))
        assert sum(counts.values())==comb(21,16)
    return maximal


if __name__=="__main__":check_extension()
