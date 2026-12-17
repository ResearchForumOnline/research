"""Three-count clocks, prime periods, composite examples and approximate designs."""
from math import gcd, pi, comb, lcm
from itertools import combinations,product
from collections import Counter
from statistics import mean
from fractions import Fraction as F
import numpy as np
from core import report,save

def orthogonal(S,m):
    return len({i%m for i in S})==len(S)

def small(a,b):
    g=gcd(a,b)
    A,B=a//g,b//g
    if orthogonal([0,A,B],3):
        return [F(i,3*g) for i in range(3)]
    t=next(i for i in (A,B,B-A) if i%2==0)
    return [F(i,2*g)+F(j,2*t*g) for i,j in product(range(2), repeat=2)]

def near(a,b):
    g=gcd(a,b)
    A,B=a//g,b//g
    s=(2*A-B)%3
    if s==2:s=-1
    assert s
    j=(((B+s-2*A)//3)*pow(A,-1,B))%B
    u=F(2+3*j,3*B*g)
    assert (b*u-F(2,3))%1==0 and (a*u-F(1,3)-F(s,3*B))%1==0
    return [F(0),u,2*u]

def reweighted(B):
    t=2*pi/(3*B)
    return np.sqrt(3)*np.sin(t)/(2+np.cos(t))

def lags(S):return sorted({j-i for i,j in combinations(sorted(S),2)})
def v2(n):return (n&-n).bit_length()-1
def parity(S):
    lev=sorted(set(map(v2,lags(S))))
    assert len(lev)<=len(S)-1
    r=[F(0)]
    for k in lev:r=r+[q+F(1,2**(k+1)) for q in r]
    return r

def defect(S,u):
    # Reduce angle rationally before numerical evaluation.
    return max(abs(np.exp(2j*pi*np.array([float((t*d)%1) for t in u])).mean()) for d in lags(S))

def period(S,p):
    # Enumerate normalized supports containing 0 (translate any feasible support).
    if not orthogonal(S,p):return None
    D=lags(S)
    ph=2*pi*np.outer(D,np.arange(p))/p
    M=np.vstack([np.ones(p),np.cos(ph),np.sin(ph)])
    y=np.eye(len(M))[0]
    for k in range(len(S),min(len(M),p)+1):
        for sub in combinations(range(1,p),k-1):
            idx=[0,*sub]
            mat=M[:,idx]
            w=np.linalg.lstsq(mat,y,rcond=1e-12)[0]
            if np.linalg.norm(mat@w-y)<1e-10 and min(w)>1e-10:return k
    raise AssertionError((S,p))

def numeric(a,b):
    # Deterministic search over a coarse three-point phase and weight mesh.
    # No global optimality is attributed to this search.
    k=np.array(list(combinations(range(1,49),2)))
    t=np.column_stack([np.zeros(len(k)),k])/49
    W=np.array([[i,j,12-i-j] for i in range(1,11) for j in range(1,12-i)])/12
    Y=np.exp(2j*pi*np.array([a,b,b-a])[:,None,None]*t[None,:,:])
    return np.abs(Y@W.T).max(axis=0).min()

def run():
    rows=[];peak=0;ns=0
    for b in range(2,121):
        for a in range(1,b):
            S=[0,a,b]
            sched=small(a,b)
            g=gcd(a,b);A=a//g;B=b//g
            base=next(p for p in range(3,b+2) if orthogonal(S,p))
            error=defect(S,sched)
            peak=max(peak,error)
            assert error<1e-12 and len(sched)<=base
            row=dict(a=a,b=b,A=A,B=B,dim=len(sched),cyclic=base,lower='',near='',upper='',mesh='',balanced='')
            if len(sched)==4:
                lo=1/(12*(A+B)+2)
                hi=2*pi/(3*B)
                d=defect(S,near(a,b))
                assert lo<=d<=hi+1e-12
                w=1/(2+np.cos(2*pi/(3*B)))
                u=near(a,b)[1]
                bal=max(abs(1-2*w+2*w*np.cos(2*pi*float((u*h)%1))) for h in lags(S))
                assert lo<=bal<=d+1e-12 and abs(bal-reweighted(B))<1e-12
                row.update(lower=lo,near=float(d),upper=hi,balanced=float(bal))
                if b<=16 and g==1:
                    v=numeric(a,b)
                    assert v>=lo-1e-12
                    ns+=1;row.update(mesh=float(v))
            rows.append(row)
    save('clock',rows)
    samples=0
    for n in range(2,8):
        for S in combinations(range(13),n):
            if S[0]!=0:continue
            u=parity(S)
            assert defect(S,u)<1e-12
            samples+=1
    pr=[]
    for p in range(3,18):
        S=[0,1,3]
        d=period(S,p)
        pr.append(dict(period=p,dimension=d))
        if p in [5,7,11,13,17]:assert d==min(7,p)
        if p%4==0:assert d==4
    save('period',pr)
    primechecks=0
    for p in (5,7,11,13):
        for a,b in combinations(range(1,p),2):
            S=[0,a,b]
            expected=1+len({x%p for d in lags(S) for x in [d,-d]})
            assert period(S,p)==expected
            primechecks+=1
    for m in [5,10,15,20,30,50,100]:
        b=lcm(*range(1,m+1))
        assert all(not orthogonal([0,1,b],j) for j in range(1,m+1))
        assert len(small(1,b))==4 and defect([0,1,b],small(1,b))<1e-12
    report('clock_summary',count=len(rows),rank=dict(Counter(r['dim'] for r in rows)),
       improved=sum(r['dim']<r['cyclic'] for r in rows),peak=float(peak),
       rank_mean=mean(r['dim'] for r in rows),cyclic_mean=mean(r['cyclic'] for r in rows),
       worst=max(r['cyclic'] for r in rows),mesh=ns,parity=samples,prime=primechecks,
       periods=[x['dimension'] for x in pr],
       weighted_beats_mesh=sum(r['balanced']<r['mesh']-1e-12 for r in rows if r['mesh']!=''),
       unweighted_beats_mesh=sum(r['near']<r['mesh']-1e-12 for r in rows if r['mesh']!=''),
       improved_weights=sum(r['balanced']<r['near']-1e-13 for r in rows if r['dim']==4))
if __name__=='__main__':run()

