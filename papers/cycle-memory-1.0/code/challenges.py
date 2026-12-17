"""Exploratory challenges added after the first suite. No training or data fitting."""
import csv,math
from itertools import product,combinations
from random import Random
from fractions import Fraction as F
import numpy as np
from core import OUT,save,report
from clocks import small,near,lags
from guards import solve,brute
from inverse import grid,needed
from quantum import X,beta

def run():
    rng=Random(511)
    # Exact vanishing by rational opposite pairs or third turns, without complex arithmetic.
    zeros=0
    for b in range(2,201):
        for a in range(1,b):
            S=small(a,b)
            for d in lags([0,a,b]):
                ang=sorted([(v*d)%1 for v in S])
                if len(S)==3:assert ang==[F(0),F(1,3),F(2,3)]
                else:assert all(ang[k+2]-ang[k]==F(1,2) for k in (0,1))
                zeros+=1
    # Irregular graph instances without a forced path. Include loops and zero prices.
    for _ in range(1000):
        n=rng.randrange(2,10)
        R=[{(rng.randrange(n),rng.randrange(n)) for _ in range(rng.randrange(1,6))} for j in range(rng.randrange(1,10))]
        c=[rng.randrange(0,10) for j in R]
        assert solve(R,c)[0]==brute(R,c)
    # Directly sweep integer ticks and compare closed endpoints without the threshold formula.
    count=0
    for key in set(tuple(s) for s in grid(8).values()):
        for e in [0,1,2,3,5]:
            x=needed(key,F(e,100))
            for d in range(x+1):
                good=all((100-e)*(100*i+d)*j>(100+e)*(100*j+d)*i for i,j in combinations(key,2))
                assert good==(d==x)
                count+=1
    # A base table with a vanishingly small positive variance can look atomic in binary64.
    eps=F(1,10**20)
    m1=(1-eps)+eps/2
    m2=(1-eps)+eps/4
    assert float(m2)-float(m1)**2==0 and m2-m1*m1>0
    # Calibration stress, all lost indices, absence of heteroscedastic shot noise.
    p=2*np.pi*np.outer(np.arange(8),[0,1,3])/8
    g=2*np.pi*np.array([[0,i,j] for i,j in product(range(3),repeat=2)])[:-1]/3
    rng2=np.random.default_rng(512)
    rows=[]
    for name,P in [('cyclic',p),('grid',g)]:
        for drop in range(8):
            M=np.delete(X(P),drop,axis=0)
            rows.append(dict(name=name,drop=drop,rank=int(np.linalg.matrix_rank(M,tol=1e-10)),
                             sigma_min=float(np.linalg.svd(M,compute_uv=False)[-1])))
    save('erasures',rows)
    # Paired win counts. Median of the paired difference is not a difference of medians.
    with (OUT/'phase.csv').open(encoding='utf-8') as f:
        losses={(r['scheme'],r['case'],float(r['phase_sd']),int(r['lost'])):float(r['loss']) for r in csv.DictReader(f)}
    comparisons=[]
    for m,s,l in [(8,0,0),(8,.03,0),(8,0,1),(8,.03,1),(9,0,0),(9,.03,0)]:
        deltas=np.array([losses['grid'+str(m),str(i),s,l]-losses['cyclic'+str(m),str(i),s,l] for i in range(500)])
        dist=np.median(deltas[rng2.integers(0,len(deltas),size=(3000,len(deltas)))],axis=1)
        a,b=np.quantile(dist,[.025,.975])
        comparisons.append(dict(n=m,sd=s,missing=l,wins=int(sum(deltas>0)),median=float(np.median(deltas)),low=float(a),high=float(b)))
    save('paired',comparisons)
    report('extra',rational_zeroes=zeros,extra_graphs=1000,interval_ticks=count,
           grid_deficient=sum(r['rank']<7 for r in rows),signed_variance=float(m2-m1*m1))
if __name__=='__main__':run()

