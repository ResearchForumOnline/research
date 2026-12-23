"""Check the extra finding for these two fixed parent sets, not every possible code.
No external data needed. Python 3.10+. See verify_v14.py for sources and attribution.
Coordinates are numbered from zero, starting with the least significant bit.
"""
from itertools import combinations,product
from collections import Counter,defaultdict
from verify_v14 import MASK, V, orbit, check_extension, distances

def positions(m):
    return [i for i in range(14) if (m>>i)&1]

def find_permutation(good):
    # A nine-bit window leaves five visible bits. The six successive visible sets
    # remove the original five coordinates one by one, replacing each by a new one.
    for init in sorted(good):
        def visit(cur,added,removed):
            if len(added)==5:
                middle=sorted(set(range(14))-set(added)-set(removed))
                return added+middle+removed
            for i in positions(cur&init):
                for j in positions(0x3fff^(cur|init)):
                    nxt=cur^(1<<i)^(1<<j)
                    if nxt in good:
                        answer=visit(nxt,added+[j],removed+[i])
                        if answer:return answer
        order=visit(init,[],[])
        if order:return order

def audit(parent):
    reps=sorted(w for w in parent if w<8192)
    sel=list(combinations(range(21),16))
    assert len(sel)==20349
    # One bit per 16-pair selection. A projection fails if two referenced words
    # coincide in its five visible positions, including words from the same orbit.
    contains=[0]*21
    for number,items in enumerate(sel):
        flag=1<<number
        for i in items:contains[i]|=flag
    allbits=(1<<len(sel))-1
    good=defaultdict(set)
    for cols in combinations(range(14),5):
        mask=sum(1<<col for col in cols)
        seen=defaultdict(int)
        eligible=allbits
        for i,rep in enumerate(reps):
            for word in orbit(rep):
                key=word&mask
                eligible &= ~(seen[key]&contains[i])
                seen[key] |= contains[i]
        while eligible:
            flag=eligible&-eligible
            good[flag.bit_length()-1].add(mask)
            eligible-=flag
    successful={}
    disjoint_count=0
    for index,masks in good.items():
        if not any(a&b==0 for a,b in combinations(masks,2)):continue
        disjoint_count+=1
        order=find_permutation(masks)
        if order is None:continue
        words=frozenset(x for i in sel[index] for x in orbit(reps[i]))
        assert sorted(order)==list(range(14))
        # Directly check spans on all 496 pairs, independent of the mask search.
        spans=[]
        for a,b in combinations(words,2):
            diff=[k for k,c in enumerate(order) if ((a^b)>>c)&1]
            spans.append(diff[-1]-diff[0]+1)
        assert min(spans)==10
        for i in range(6):
            retained=order[:i]+order[i+9:]
            mask=sum(1<<c for c in retained)
            assert len({w&mask for w in words})==32
        assert distances(words)[6]==672
        successful[words]=order
    # In these completions the 10 rows other than the pivot each yield two
    # tagged mirror pairs. Every successful set picks eight such four-word groups.
    pivot=(V[0]^V[8])>>2
    common=sorted({x>>2 for x in reps if x%4==1 and (((x>>2)^pivot)<<2|2) in parent})
    assert len(common)==10
    matched={frozenset(w for r in group for x in ((r<<2)|1,((r^pivot)<<2)|2)
                       for w in orbit(x)) for group in combinations(common,8)}
    assert len(good)==3645 and disjoint_count==len(successful)==45
    assert set(successful)==matched and frozenset(V) in successful
    print("Counts of usable five-coordinate projections",dict(Counter(map(len,good.values()))))
    print("Total with any usable projection",len(good))
    print("Selections with disjoint usable projections",disjoint_count)
    print("Selections with a full nine-bit burst layout",len(successful))
    print("V14 witness in least-significant-bit numbering",successful[frozenset(V)])
    print("Minimum span for four interleaved lanes",4*(10-1)+1)
    return set(successful)

if __name__=='__main__':
    if not __debug__:raise SystemExit("Run without -O to enable checks.")
    parents=check_extension()
    first,second=[audit(C) for C in parents]
    assert first==second
    print("Both completions give exactly the same 45 qualifying word sets.")
