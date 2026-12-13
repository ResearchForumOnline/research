"""Recalculate tables for papers 02–10. No external packages required. Python 3.12."""
from math import exp, factorial, comb, perm, log2, sqrt
from fractions import Fraction as F
from itertools import product, combinations, permutations
from pathlib import Path
import csv, json
D=Path(__file__).resolve().parent/'data'
out={}
# 02. Successive approximation at x=1 with and without analytic tail closure.
g=.8; r=.5
def trunc(n): return sum(g**j*exp(-r**(2*j)) for j in range(n))
def closure(n): return trunc(n)+g**n/(1-g)
truth=closure(50)
out['02']={n: [abs(trunc(n)-truth),abs(closure(n)-truth),(g*r*r)**n/(1-g*r*r)] for n in (1,3,6,9,12)}
assert all(a[1]<=a[2]+1e-14 for a in out['02'].values())
# 03. Exchangeable five-voter moment polytope. Its vertices have <=3 positive masses.
def extremes(p,rho):
    mu=5*p; second=20*(p*p+rho*p*(1-p))+mu
    feasible=[]
    for t in combinations(range(6),3):
        w={}
        for i in t:
            j,k=[h for h in t if h!=i]
            w[i]=(second-(j+k)*mu+j*k)/((i-j)*(i-k))
        if min(w.values())<0: continue
        assert sum(w.values())==1 and sum(i*v for i,v in w.items())==mu
        assert sum(i*i*v for i,v in w.items())==second
        feasible.append((sum(v for i,v in w.items() if i>=3),w))
    feasible.sort(key=lambda a:a[0])
    return [[str(s),{str(i):str(v) for i,v in w.items() if v}] for s,w in [feasible[0],feasible[-1]]]
out['03']={str(t):extremes(F(7,10),t) for t in (F(0),F(1,4),F(1,2),F(1))}
# 04. Breadth-first search from all labels. Image-set size one witnesses synchronisation.
def distribution(d,m):
    labels=tuple(range(d))
    functions=list(product(labels,repeat=d))
    counts=[0,0,0,0]
    for gens in product(functions,repeat=m-1):
        if all(a==labels for a in gens): counts[0]+=1
        elif all(len(set(a))==d for a in gens): counts[1]+=1
        else:
            start=frozenset(labels); seen={start}; todo=[start]
            for s in todo:
                for a in gens:
                    ns=frozenset(a[i] for i in s)
                    if ns not in seen: seen.add(ns); todo.append(ns)
            counts[2+int(any(len(s)==1 for s in seen))]+=1
    assert sum(counts)==d**(d*(m-1)) and sum(counts[:2])==factorial(d)**(m-1)
    return counts
out['04']={str(pair):distribution(*pair) for pair in [(2,3),(3,2),(3,3),(3,4),(4,3)]}
# 05. Last enabled edge into phase j requires every earlier edge on that label path.
def guarded(m):
    same=bad=screened=0
    L=m-1
    for bits in product([0,1],repeat=4*L):
        rows,edges=bits[:2*L],bits[2*L:]
        reachable={(b,0) for b in (0,1)}
        for j in range(L):
            for b in (0,1):
                if (b,j) in reachable and edges[2*j+b]:reachable.add((b,j+1))
        ok=all(j==0 or rows[2*(j-1)+b]==b for b,j in reachable)
        # Independent full trace search with resets and labelled origins.
        todo=[(b,0,b) for b in (0,1)]; seen=set(todo)
        for b,j,origin in todo:
            successors=[(rows[2*(j-1)+b] if j else b,0,origin)]
            if j<L and edges[2*j+b]:successors.append((b,j+1,origin))
            for s in successors:
                if s not in seen:seen.add(s);todo.append(s)
        assert ok==all(b==o for b,j,o in todo)
        stable=all(x==k%2 for k,x in enumerate(rows))
        if stable:same+=1
        elif ok:screened+=1
        else:bad+=1
    assert same+screened==((2*4**L+1)//3)**2
    return [same,screened,bad]
out['05']={m:guarded(m) for m in (2,3,4,5)}
# 06. Cardinalities and maximum point masses in three declared sampling laws.
sizes=[perm(9,i) for i in range(6,10)]
assert sizes==[sum(1 for _ in permutations(range(9),k)) for k in range(6,10)]
out['06']={'counts':sizes,'bits':[log2(sum(sizes)),log2(4*sizes[0]),log2(sizes[0]/.7)]}
# 07. Independent device availability, split vs bundled custody.
def custody(n,p):
    def probs(k):return [1-p,p][k]
    def mass(bits):
        y=1
        for b in bits:y*=probs(b)
        return y
    joint=sum(mass(v) for v in product(range(2),repeat=n) if any(v))
    split=sum(mass(v) for v in product(range(2),repeat=2*n) if any(v[:n]) and any(v[n:]))
    assert abs(joint-(1-(1-p)**n))<1e-12 and abs(split-joint**2)<1e-12
    return [joint,split]
out['07']={str((n,p)):custody(n,p) for n in (1,2,3) for p in (.9,.01)}
# 08. Discriminate equal-prior conditional states before and after public disclosure.
def guess(c):
    s=sqrt(1-c*c)
    # Delta = .5 |0><0| - .5 |e><e| with |e>=(c,s).
    aa,ab,dd=.5*(1-c*c),-.5*c*s,-.5*s*s
    delta=sqrt((aa-dd)**2+4*ab**2)
    eig=[(aa+dd+sign*delta)/2 for sign in [-1,1]]
    p=(1+sum(map(abs,eig)))/2
    assert abs(p-(1+s)/2)<1e-12
    return [p,-log2(p)]
out['08']={c:guess(c) for c in [0,.5,.8,.95,1]}
# 09. Compare strict outcomes, one row per question. Rows in each pair are reused.
with (D/'paired.csv').open() as f:rows=list(csv.DictReader(f))
assert len(rows)==len(set(r['case'] for r in rows))==36
def contrasts(group):
    a=[r for r in rows if group=='all' or r['group']==group]
    sets=[{r['case'] for r in a if r[h]=='1'} for h in list(rows[0])[2:]]
    lower=[sets[i]&sets[i+1] for i in range(0,6,2)]
    upper=[sets[i]|sets[i+1] for i in range(0,6,2)]
    best=upper[0]|upper[1]; cand=lower[2]
    return {'both':list(map(len,lower)),'either':list(map(len,upper)),'old_union':len(best),
        'new_only':sorted(cand-best),'old_only':sorted(best-cand),'shared':len(cand&best)}
out['09']={g:contrasts(g) for g in ['all','tools','reasoning']}
# 10. Complete finite join. Two actions, two runs per action, two versions, two destinations.
# Contexts are (action, run, version, destination), all synthetically labelled.
contexts=list(product(range(2),repeat=4))
def join(mask):
    pairs=[(x,y) for x in contexts for y in contexts if all(x[i]==y[i] for i in mask)]
    return [len(pairs),sum(x!=y for x,y in pairs)]
out['10']={k:join(range(k)) for k in range(5)}
for k in range(5):
    for subset in combinations(range(4),k):assert join(subset)==out['10'][k]
print(json.dumps(out,indent=2))
