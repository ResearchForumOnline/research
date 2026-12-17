"""Inverse probabilities on the public QKE product grid and a separate design problem."""
from collections import defaultdict, Counter
from itertools import combinations, product
from math import log, inf
from fractions import Fraction as F
import csv,hashlib
from core import ROOT,save,report

def grid(n):
    g=defaultdict(list)
    for q,r,t in product(range(1,n+1),repeat=3):
        g[q*r,q*t].append(q)
    for (a,b),s in g.items():
        # Invert independently by divisibility and the declared box.
        assert s==[v for v in range(1,n+1) if a%v==b%v==0 and max(a,b)<=n*v]
    return g

def gap(i,j,e):
    d=(1-e)*j-(1+e)*i
    return (200*e*i*j)//d+1 if d>0 else inf

def needed(s,e):
    return max((gap(i,j,e) for i,j in zip(s,s[1:])),default=0)

def feasible(s,d,e):
    return all((100*i+d)*j*(1-e)>(100*j+d)*i*(1+e) for i,j in combinations(s,2))

def read(name,digest):
    f=ROOT/'inputs'/name
    assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
    with f.open(encoding='utf8') as h:return list(csv.DictReader(h))

def run():
    P=read('predictions.csv','28e204b671bd80e22c2ea500c2a65bac7547f405cae67609dbcc13d8c69d9e8b')
    C=read('curves.csv','411cc619d93450ddd3073b4a3c53673dfdc90121e219e67d85063ee2e6c9d912')
    g=grid(8)
    oracle=sum(len(s)*log(len(s)) for s in g.values())/512
    old=[]
    for c in C:
        if c['evaluation']!='heldout':continue
        col=c['arm']+c['round']
        p=[r for r in P if r['rate']==c['rate'] and r['evaluation']=='heldout']
        assert len(p)==len(g)==len({(r['a'],r['b']) for r in p})
        good=0
        for r in p:
            s=g[int(r['a']),int(r['b'])]
            assert s==[int(a) for a in r['original_digits']]
            good+=int(r[col]) in s
        assert good==int(c['matches']) and float(c['source_nll'])>=oracle-1e-8
        old.append(dict(rate=c['rate'],arm=col,correct=good,archive_loss=c['source_nll'],oracle_loss=round(oracle,10)))
    save('archive',old)
    rows=[];checks=0
    for n in [8,12,16,24]:
        G=grid(n)
        data=Counter(tuple(s) for s in G.values())
        for pct in [0,1,2,3,5,7,10]:
            e=F(pct,100)
            ticks={s:needed(s,e) for s in data}
            bad=sum(len(s)*w for s,w in data.items() if ticks[s]==inf)
            for s,d in ticks.items():
                assert d==max((gap(i,j,e) for i,j in combinations(s,2)),default=0)
                if d!=inf:
                    assert feasible(s,d,e) and (not d or not feasible(s,d-1,e))
                    checks+=1
            row=dict(n=n,pct=pct,keys=len(G),impossible=bad,fixed='',ambiguous='',by_size='',by_pair='',unsafe_2x='')
            if not bad:
                budget={k:max(d for s,d in ticks.items() if len(s)==k) for k in set(map(len,data))}
                M=max(ticks.values())
                def avg(f):return round(sum(w*len(s)*f(s) for s,w in data.items())/(100*n**3),8)
                row.update(fixed=M/100,ambiguous=avg(lambda s:M*(len(s)>1)),by_size=avg(lambda s:budget[len(s)]),
                           by_pair=avg(lambda s:ticks[s]),unsafe_2x=sum(w*len(s) for s,w in data.items() if not feasible(s,ticks[s],2*e)))
                assert row['by_pair']<=row['by_size']<=row['ambiguous']<=row['fixed']
            rows.append(row)
    save('design',rows)
    # A different prior shows why uniform conditional prediction is not universal.
    tot=sum(sum(s) for s in g.values())
    weighted=sum(sum(s)*log(len(s)) for s in g.values())/tot
    optimal=sum(sum(q*log(sum(s)/q) for q in s) for s in g.values())/tot
    report('inverse_summary',counts=dict(Counter(map(len,g.values()))),entropy=oracle,archived=len(old),
           design_checks=checks,tilt_uniform=weighted,tilt_bayes=optimal,
           prior_ceiling=sum(max(s) for s in g.values())/tot,prior_smallest=sum(min(s) for s in g.values())/tot)
if __name__=='__main__':run()

