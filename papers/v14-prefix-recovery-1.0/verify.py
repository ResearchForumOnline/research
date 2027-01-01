"""Finite verification for Prefix recovery in V14. Python >= 3.10. MIT.
Shafaet Brady Hussain, 2027. See README.md for provenance.
Offline. Run python -IB verify.py [--widths]. No file writes.
"""
from itertools import combinations, permutations, product
from collections import Counter
from math import factorial
import sys

if not __debug__:
    raise SystemExit("Assertions must remain enabled.")
W = (3629, 7257, 6325, 4461, 733, 1465, 2929, 5857, 6458, 2894, 4002, 1658, 5578, 4782, 7270, 502, 15882, 9114, 11602, 10806, 14726, 12382, 13490, 9926, 10525, 13453, 14917, 15649, 11921, 10057, 9125, 12753)
U = (1 << 14) - 1
pairs = ((0,1), (2,10), (5,13), (7,11), (9,12))
mid = (3,4,6,8)
mate = {k: a+b-k for a,b in pairs for k in (a,b)}
coords = range(14)
indices = [tuple(k for k in coords if (s>>k)&1) for s in range(U+1)]

def mask(v):
    return sum(1<<k for k in v)

def label(x):
    b = lambda i: (x>>i)&1
    return b(10)^b(11), b(0)+(b(11)^b(12))

assert len(set(W)) == 32 and len(set(map(label,W))) == 6
L = {x^y for x,y in combinations(W,2) if label(x)!=label(y)}
F = {x^y for x,y in combinations(W,2)}
assert (len(L),len(F)) == (98,115)

# Method 1. Minimum projected distance of a separating pair.
def distances(ds):
    return [min((s&d).bit_count() for d in ds) for s in range(U+1)]

# Method 2. Project each row and delete a coordinate at a time.
# Break ties by taking the least number of deletions until ambiguity.
def deletion(target):
    depth = []
    for s in range(U+1):
        seen = {}
        collision = any(seen.setdefault(x&s,target(x))!=target(x) for x in W)
        depth.append(0 if collision else 1+min(depth[s-(1<<k)] for k in indices[s]))
    return depth

D, H = distances(L), distances(F)
assert D == deletion(label) and H == deletion(lambda x:x)
assert D[U] == H[U] == 6
I = {s for s in range(U+1) if H[s] and s.bit_count()==5}
assert I == set(map(mask,product(*pairs))) and len(I)==32

def profile(w,d):
    s,p = 0,[]
    for t,k in enumerate(w,1):
        s |= 1<<k
        if d[s] > len(p):
            p.append(t)
    return tuple(p)

def minima(d):
    ans = []
    for e in range(6):
        r = min(s.bit_count() for s in range(U+1) if d[s]>e)
        good = [indices[s] for s in range(U+1) if d[s]>e and s.bit_count()==r]
        ans.append((r,len(good)))
        if len(good)<=4:
            print('Minimal sets',e,good)
    return ans

assert minima(D)==[(4,2),(7,100),(9,2),(11,4),(13,14),(14,1)]
assert minima(H)==[(5,32),(7,80),(10,232),(12,91),(13,14),(14,1)]
for s in I:
    for j in range(5):
        assert {(D[s|mask(c)],H[s|mask(c)]) for c in combinations(mid,j)}=={(1+(j>=3),)*2}

for z in (0,1):
    c = (z,2,3,5,6,7,9,11,13)
    assert D[mask(c)]==3 and all(D[mask(t)]==1 for t in combinations(c,7))
    for y in (7,11):
        assert D[mask((z,2,3,4,5,6,8,9,10,12,y))]==4
    for y in (2,9):
        assert D[mask((z,10,11,12,5,*mid,y))]==3

def frontier(d):
    # A prefix subset fixes all future transitions. Compare equal-length
    # vectors only at that subset. Lost paths are strictly dominated.
    records = [Counter({():1})]
    for s in range(1,U+1):
        counts = Counter()
        for k in indices[s]:
            r = s-(1<<k)
            extra = (s.bit_count(),) if d[s]>d[r] else ()
            for u,num in records[r].items():
                counts[u+extra] += num
        records.append(Counter({u:counts[u] for u in counts
          if not any(v!=u and all(i<=j for i,j in zip(v,u)) for v in counts)}))
    return records[-1]

A,B,C = (4,7,10,11,13,14),(5,8,9,12,13,14),(5,7,10,12,13,14)
assert frontier(D) == {A:248832,B:8985600}
assert frontier(H) == {C:19906560}
print('Unrestricted',frontier(D),frontier(H))

def family(a):
    return set(a[:2])=={10,12} and set(a[2:4]) in ({0,11},{1,11}) and a[4]==5

def count():
    ld,hd = Counter(),Counter()
    for s in I:
        for a in permutations(indices[s]):
            b = tuple(mate[i] for i in a)
            assert all(mask(a[j:]+b[:j]) in I for j in range(6))
            for m in permutations(mid):
                w = a+m+b
                p,q = profile(w,D),profile(w,H)
                assert family(a)==(p==(4,8,10,11,13,14))
                if family(a):
                    assert (q[2]==10)==(a[0]==12)
                ld[p]+=1
                hd[q]+=1
    return ld,hd

ld,hd = count()
assert ld == {(5,8,10,12,13,14):58080,
              (5,8,10,11,13,14):4416,
              (5,8,11,12,13,14):27360,
              (4,8,10,12,13,14):1824,
              (4,8,10,11,13,14):192,
              (4,8,11,12,13,14):288}
assert hd == {(5,8,10,12,13,14):55296,(5,8,11,12,13,14):36864}
print('Width nine',ld,hd)

def width(w):
    for n in range(9,0,-1):
        if all(H[U^mask(w[j:j+n])] for j in range(15-n)):
            return n
    return 0

def widths(T,d):
    # Only traverse prefixes on a path to exactly T.
    edges = [[] for _ in range(U+1)]
    for s in range(U,-1,-1):
        if d[s]!=sum(t<=s.bit_count() for t in T):
            continue
        for k in indices[U^s]:
            z = s+(1<<k)
            if z==U or edges[z]:
                edges[s].append(z)
    p,counts = [0]*15,Counter()
    def visit(s):
        if s==U:
            for n in range(9,0,-1):
                if all(H[U^p[j]^p[j+n]] for j in range(15-n)):
                    counts[n]+=1
                    return
            counts[0]+=1
        else:
            for z in edges[s]:
                p[z.bit_count()]=z
                visit(z)
    visit(0)
    return counts

witnesses = [[12,10,0,11,5,3,4,6,8,9,2,1,7,13],[0,10,12,11,3,4,6,5,8,2,9,1,7,13],[2,0,3,5,9,7,6,11,13,1,10,4,8,12],[2,5,0,7,9,3,12,4,6,11,1,10,8,13]]
for w,t,d,k in zip(witnesses,[(4,8,10,11,13,14),A,B,C],[D,D,D,H],[9,8,8,8]):
    assert set(w)==set(coords) and profile(w,d)==t and width(w)==k
    print('Example',w,t,k)
for e,(i,j) in enumerate(((0,5),(2,6),(6,15),(0,10),(0,25),(0,16))):
    t = (4,8,10,11,13,14)[e]
    s = mask(witnesses[0][:t-1])
    erased = (W[i]^W[j])&s
    assert label(W[i])!=label(W[j]) and erased.bit_count()==e
    print('Sharpness',e,i,j,indices[erased])
if '--widths' in sys.argv:
    for t,d,expected in [(A,D,{5:31872,6:124346,7:83956,8:8658}),
                          (B,D,{5:967232,6:4058208,7:3644152,8:316008}),
                          (C,H,{5:1327104,6:9345024,7:8226816,8:1007616})]:
        histogram = widths(t,d)
        print('Widths',t,histogram,flush=True)
        assert histogram==expected
print('Success')
