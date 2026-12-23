"""Second implementation for the finite one-pair bound in Quantum Seal VI (2026).
See https://github.com/ResearchForumOnline/research/blob/4acfb62f261ac2e2aa30bcbea1f040f8c98d47b4/papers/quantum-seal-vi-1.0/BOUND.md
This is a check of a model of mean response accuracy, not a hardware experiment.
Uses Python >=3.10 and NumPy. No author code, tables, network or input required.
"""
from itertools import product
from math import isqrt
from functools import cache
import numpy as np
import json
from pathlib import Path

# Counts have units of D = twice the total expected number of errors.
# Use 10^9 units per count. t=2p-1 and v=sqrt(2)*t at p=.826.
U=10**9
T=652000000
def updiv(a,b):return -((-a)//b)
@cache
def credit(a,b):
    return 1+isqrt(2*T*T*(a*a+b*b)-1) if a or b else 0
G=28*T-16*U
TARGET=160*U+4*G
def budget(k):return (k-4)*G
# For a face retaining i and j profitable occurrences of each parity, at
# most min(2,i)+min(2,j) of those are centers. Optimistically let every
# template choose the most favorable split without consulting other faces.
one=[10**16]*29
for i,j in product(range(15),repeat=2):
    d=28-i-j
    one[d]=min(one[d],4*U+28*T-credit(i,j)-U*(min(2,i)+min(2,j)))
fines=[[0]]
for n in range(1,9):
    prev=fines[-1]
    row=[10**16]*(len(prev)+28)
    for a,x in enumerate(prev):
        for b,y in enumerate(one):row[a+b]=min(row[a+b],x+y)
    assert all(x<y for x,y in zip(row,row[1:]))
    fines.append(row)
def cap(n):
    # Minimize over both direct and assisted omissions, even allowing
    # direct omissions to outnumber all the available direct candidates.
    bound=0
    for d in range(28*n+9*(16-2*n)+1):
        least=min(v+(d-i)*U for i,v in enumerate(fines[n]) if i<=d)
        if n==8:least+=(32+d)*(U-credit(1,0))
        if least<=budget(n):bound=d
    return bound
caps={k:cap(k) for k in range(5,9)}

# Four cells each with alphabet 0..3; 4 means that pair is free.
# Form a new realization of the stabilizer as a generator closure.
# Slot 0 is the anchored free pair. Order faces differently from the paper.
words=list(product(range(4),repeat=4))
faces=sorted((q for q in product(range(5),repeat=4) if q.count(4)==1),
             key=lambda q:(q[0]!=4,tuple(q)))
idx={q:i for i,q in enumerate(faces)}
assert faces[0]==(4,0,0,0)
def swap(q,i,j):
    a=list(q);a[i],a[j]=a[j],a[i];return tuple(a)
def edit(q,i,m):
    return q[:i]+(m[q[i]],)+q[i+1:]
def group():
    generators=[]
    def add(f):generators.append(bytes(idx[f(q)] for q in faces))
    add(lambda q:swap(q,1,2))
    add(lambda q:swap(q,2,3))
    for i in (0,1):add(lambda q:edit(q,i,[0,2,1,3,4]))
    add(lambda q:edit(q,0,[1,0,3,2,4]))
    g=[bytes(range(256))];done=set(g)
    for r in g:
        for h in generators:
            x=r.translate(h)
            if x not in done:g.append(x);done.add(x)
    assert len(g)==384 and all(row[0]==0 for row in g)
    return np.frombuffer(b''.join(g),dtype=np.uint8).reshape(len(g),256)
H=group()
def dist(x,y):return sum((a^b).bit_count() for a,b in zip(x,y) if a!=4)
def balls(points):
    distances=[[dist(q,x) for x in words] for q in points]
    layers=[[sum(1<<i for i,d in enumerate(row) if d<=r) for row in distances] for r in range(3)]
    return distances,*layers
A,F0,F1,F2=balls(faces)
D,B0,B1,B2=balls(words)
assert all(x.bit_count()==28 for x in F1) and all(x.bit_count()==9 for x in B1)
# Independent check of the witnesses. Convert bit strings to our tuple order.
def witness():
    # Truth tables of affine functions on the eight 3-bit inputs.
    aff=[sum((b^((m&r).bit_count()&1))<<r for r in range(8)) for m in range(8) for b in range(2)]
    hist=[min(D[y][s] for y in aff) for s in range(256)]
    assert sum(hist)==352 and max(hist)==2
    print('Classical distance distribution',[hist.count(i) for i in range(3)],flush=True)
    centres=(232,227,111,100,54,61,177,186)
    q=[idx[words[i][:-1]+(4,)] for i in (0,140,212,88)]
    counts=[[0,0] for i in q];base=0
    for s in range(256):
        r,i=min((A[i][s],i) for i in q)
        d=min(D[y][s] for y in centres)
        if r<d:
            counts[q.index(i)][(s&3).bit_count()%2]+=1
            base+=r+1
        else:base+=d
    assert counts==[[14,14]]*4 and base==416
    assert (512-base)*U+112*T==TARGET
    print('Witness, parity counts and cost before bias',counts,base,flush=True)

# Every set covering a fixed anchor is represented by the lexicographically
# earliest sorted image under H. For each prefix evaluate all feasible
# next faces in batches with unsigned integer sorting. Compare packed keys.
def extensions(S,cover,limit):
    cand=[j for j in range(S[-1]+1,256) if 28*(len(S)+1)-(cover|F1[j]).bit_count()<=limit]
    if not cand:return
    m=len(S)
    p=H[:,S[1:]]
    # For a canonical prefix P, any image with a larger smallest element
    # can still improve the extension by inserting an element before P.
    # Directly test full tuples by the first unequal component.
    cand=np.array(cand,dtype=np.uint8)
    if m>1:
        # Existing sorted image R with R[0] > P[0] can challenge only for a
        # small added value. Keep every row and reject such values explicitly.
        p=np.sort(p,axis=1)
        ok=(H[:,cand].min(axis=0)>=S[1])
        cand=cand[ok]
    if not len(cand):return
    # Simple exact lexicographic implementation with no prefix approximation.
    for z in cand.tolist():
        block=np.column_stack((p,H[:,z]))
        block.sort(axis=1)
        v=True
        for i,a in enumerate(S[1:]+(z,)):
            if not len(block):break
            if block[:,i].min()<a:v=False;break
            block=block[block[:,i]==a]
        if v:yield S+(z,),cover|F1[z]

def mask_union(table,names):
    m=0
    for a in names:m|=table[a]
    return m
# New bound. The Euclidean norm is convex on every line of fixed x+y.
# Enclose all permissible count ratios in [a/(a+b+s), (a+r)/(a+r+b)].
# The chord for these two *rays* gives a linear upper bound for every
# possible assigned count pair. Charge each undecided word its largest rate.
@cache
def chord(x,y,u,v):
    det=u*y-x*v
    if det==0:
        if x+y and u+v:return (updiv(credit(x,y),x+y),)*2
        return credit(1,0),credit(1,0)
    l,h=credit(x,y),credit(u,v)
    return updiv(h*y-l*v,det),updiv(l*u-h*x,det)
@cache
def choices(a,b,r,s,m):
    x,y=a,b+s
    u,v=a+r,b
    if u*y==x*v:return [chord(x,y,u,v)]
    rays=[(i*u+(m-i)*x,i*v+(m-i)*y) for i in range(m+1)]
    return [chord(*e,*f) for e,f in zip(rays,rays[1:])]
def envelope(Q,C):
    slots=[[0,0,0,0] for _ in Q]
    ties=[];loss=0
    for s in range(256):
        ds=[A[i][s] for i in Q]
        d=min((D[j][s] for j in C),default=99)
        r=min(ds)
        loss+=min(d,1+r)
        if d<=r:continue
        match=[(i,words[s][faces[f].index(4)].bit_count()%2) for i,f in enumerate(Q) if ds[i]==r]
        if len(match)>1:ties.append(match)
        for i,p in match:slots[i][p+2*(len(match)>1)]+=1
    def mass(coeffs):
        saved=sum(a*cx+b*cy for (a,b,r,s),(cx,cy) in zip(slots,coeffs))
        saved+=sum(max(coeffs[i][p] for i,p in tie) for tie in ties)
        return (512-loss)*U+saved
    for m in (1,2,3):
        candidates=[choices(*z,m) for z in slots]
        best=max(mass(c) for c in product(*candidates))
        if best<TARGET:break
    return best,m

def finish(Q,near,stats):
    k=len(Q);n=16-2*k;cap=caps[k]
    exact=mask_union(F0,Q);wide=mask_union(F2,Q)
    base=28*k-near.bit_count()
    # Process direct words in ascending fixed numerical order. Independently
    # update feasible candidates on adding a center. Every overlap is monotone.
    def rec(pick,c0,c1,c2,pool,used):
        remain=n-len(pick)
        if remain:
            seen=c1|near
            gaps=[(B1[y]&seen).bit_count() for y in pool]
            good=[(y,c) for y,c in zip(pool,gaps) if c+used<=cap]
            if len(good)<remain:return
            prices=sorted(c for y,c in good)
            if used+sum(prices[:remain])>cap:return
            ids=[y for y,c in good]
            slack=cap-used-sum(prices[:remain-1])
            for i in range(len(ids)-remain+1):
                y,c=good[i]
                if c<=slack:rec(pick+(y,),c0|B0[y],c1|B1[y],c2|B2[y],ids[i+1:],used+c)
            return
        stats[1]+=1
        # A direct center wins if its distance equals the smallest static
        # distance to a face. Otherwise a closer face can take the assignment.
        dwin=c0|(c1&~exact)
        awin=(near|c1)&~dwin
        af=28*k-awin.bit_count()
        df=9*n-dwin.bit_count()
        assert af+df==used
        missing=256-(near|c2).bit_count()
        far=256-(wide|c2).bit_count()
        if fines[k][af]+df*U+missing*(U-credit(1,0))+far*credit(1,0)>budget(k):return
        stats[2]+=1
        ceiling,divisions=envelope(Q,pick)
        if divisions>1:
            print('Refined',Q,'pieces per variable',divisions,'bound',ceiling,flush=True)
        stats[3]=max(stats[3],ceiling)
        if ceiling>=TARGET:
            stats[4]+=1
            if stats[4]<3:print('Additional work needed for',Q,pick,ceiling,flush=True)
    rec((),0,0,0,list(range(256)),base)

def run():
    witness()
    assert caps=={5:3,6:8,7:14,8:12}
    print('Overlap limits',caps,'target',TARGET,flush=True)
    current=[((0,),F1[0])];out={}
    for k in range(2,9):
        limit=max(caps[i] for i in caps if i>=k)
        current=[x for parent,m in current for x in extensions(parent,m,limit)]
        print('Depth',k,len(current),flush=True)
        if k<5:continue
        stats=[0,0,0,0,0]
        for Q,near in current:
            if 28*k-near.bit_count()<=caps[k]:
                stats[0]+=1;finish(Q,near,stats)
        print('classes, completions, chord tests, max scaled chord bound, unresolved',stats,flush=True)
        out[k]=stats
    Path('seal_results.json').write_text(json.dumps(dict(scale=U,target=TARGET,limits=caps,results=out),indent=2))
    assert all(t[4]==0 for t in out.values())
if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions must be enabled')
    run()
