"""Offline schedule selector. Inputs are dimensionless. No hardware submission."""
import argparse,math
import numpy as np
from wall import evolve,G,D,prob,avg,line,circuit
from core import save,report,ROOT

def plans(ratio=1,latency=0,cap=16):
    # ratio=absolute central shift / hopping; latency=J times each frozen switch delay
    if not (0<=ratio<=100 and 0<=latency<=100 and 1<=cap<=1024):raise ValueError("Check parameter ranges")
    omega=math.sqrt(2+ratio**2/4)
    for m in range(1,cap+1):
        q=omega/math.sqrt(2)*math.sin(math.pi/(2*m))
        if q>1+1e-14:continue
        t=math.asin(min(1,q))/omega
        W=evolve(G-ratio*D,t)@evolve(G+ratio*D,t)
        U=np.linalg.matrix_power(W,m)
        assert abs(prob(U)-1)<1e-10 and abs(avg(U)-1)<1e-10
        yield dict(ratio=ratio,delay=latency,pairs=m,duration=t,active=2*m*t,
                   elapsed=2*m*t+(2*m-1)*latency,probability=prob(U))

def check():
    rows=[]
    for r in [0,.5,1,2,4,8]:
        for dt in [0,.0001,.001,.003,.01,.03,.1]:
            a=list(plans(r,dt,32))
            assert all(x['active']>=math.pi/math.sqrt(2)-1e-12 for x in a)
            rows.extend(a)
    save("planner",rows)
    report("planner_summary",tests=len(rows),best=[[k,min(plans(1,k,32),key=lambda w:w['elapsed'])['pairs']]
                            for k in [0,.0001,.001,.003,.01,.03,.1]])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ratio',type=float,default=1,help='positive central shift divided by hopping')
    p.add_argument('--delay',type=float,default=.01,help='frozen switch time multiplied by J')
    p.add_argument('--max-pairs',type=int,default=16)
    p.add_argument('--check',action='store_true')
    o=p.parse_args()
    if o.check:check()
    else:
        rows=list(plans(o.ratio,o.delay,o.max_pairs))
        if not rows:raise SystemExit('No exact equal-pair schedule under this cap.')
        b=min(rows,key=lambda x:x['elapsed'])
        print("Best exact alternating equal-pair schedule under this cap")
        print(b)
        print("Control bits (1 positive, 0 negative):","10"*b['pairs'])
        print("Open reference time:",math.pi/math.sqrt(2))
        print("Units 1/J. Delay assumes completely frozen dynamics. No device submitted.")

