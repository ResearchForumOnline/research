"""Shared guard repair. Independent integer max-flow and exhaustive subset search."""
from itertools import combinations,product
from random import Random
from collections import deque,defaultdict
from core import save,report

def reachable(R,off):
    seen={0}
    while True:
        S=seen|{v for j,E in enumerate(R) if j not in off for u,v in E if u in seen}
        if S==seen:return 1 in S
        seen=S

def sets(ids):
    for k in range(len(ids)+1): yield from combinations(ids,k)

def brute(R,c):
    best=sum(c)
    for choice in sets(list(range(len(c)))):
        w=sum(c[i] for i in choice)
        if w<best and not reachable(R,choice): best=w
    return best

def hull(E):
    return set(product({u for u,_ in E},{v for _,v in E}))

def flow(arcs):
    C=defaultdict(int)
    adj=defaultdict(list)
    for u,v,w in arcs:
        C[u,v]+=w
        adj[u].append(v)
        adj[v].append(u)
    total=0
    while True:
        q=deque([0])
        parent={0:None}
        while q and 1 not in parent:
            u=q.popleft()
            for v in adj[u]:
                if v not in parent and C[u,v]>0:
                    parent[v]=u
                    q.append(v)
        if 1 not in parent:return total,set(parent)
        v=1
        path=[]
        while v:
            path.append((parent[v],v))
            v=parent[v]
        w=min(C[e] for e in path)
        for u,v in path:
            C[u,v]-=w
            C[v,u]+=w
        total+=w

def solve(R,c,force=False):
    H=sum(c)+1
    irr=[];base=[]
    for j,E in enumerate(R):
        if len(E)==1:
            u,v=next(iter(E))
            base.append((u,v,c[j]))
        elif force or hull(E)==E:
            a,b=-2*j-1,-2*j-2
            base.extend((u,a,H) for u in {u for u,v in E})
            base.extend((b,v,H) for v in {v for u,v in E})
            base.append((a,b,c[j]))
        else: irr.append(j)
    best=H
    for off in sets(irr):
        arcs=base+[(u,v,H) for j in irr if j not in off for u,v in R[j]]
        cost,S=flow(arcs)
        if cost>=H:continue
        cut=set(off)|{j for j,E in enumerate(R) if any(u in S and v not in S for u,v in E)}
        val=cost+sum(c[j] for j in off)
        if not force:assert sum(c[j] for j in cut)==val
        assert not reachable(R,cut)
        best=min(best,val)
    return best,2**len(irr)

def run():
    rng=Random(20261217)
    tests=[]
    for nirr,rep in product(range(6),range(100)):
        R=[{(0,2)},{(2,3)},{(3,1)},{(0,4)},{(4,1)}]
        for j in range(5):
            src=rng.sample([0,2,3,4,5,6,7],2)
            dst=rng.sample([x for x in [1,2,3,4,5,6,7] if x not in src],2)
            E=set(zip(src,dst)) if j<nirr else set(product(src,dst))
            R.append(E)
        c=[rng.randrange(1,13) for _ in R]
        val,k=solve(R,c)
        opt=brute(R,c)
        upper,_=solve(R,c,True)
        assert val==opt<=upper
        tests.append(dict(irregular=nirr,rep=rep,optimal=opt,hull=upper,cuts=k,repeated=32,subsets=1024))
    save('guard',tests)
    # Exhaustive all two-label relations on a loopless directed triangle.
    E=[(i,j) for i,j in product(range(3),repeat=2) if i!=j]
    rel=[set(z) for z in sets(E) if z]
    count=0
    for R in product(rel,repeat=2):
        for c in [(1,1),(1,3)]:
            assert solve(R,c)[0]==brute(R,c)
            count+=1
    example=[{(0,2),(3,1)},{(0,1)}]
    assert solve(example,[7,1])[0]==1 and solve(example,[7,1],True)[0]==8
    report('guard_summary',exhaustive=count,n=len(tests),cuts=sum(t['cuts'] for t in tests),
           extra=sum(t['hull']-t['optimal'] for t in tests),bad=sum(t['hull']>t['optimal'] for t in tests),
           worst=max(t['hull']-t['optimal'] for t in tests),
           by_n=[[j,sum(t['hull']>t['optimal'] for t in tests if t['irregular']==j)] for j in range(6)])
if __name__=='__main__':run()

