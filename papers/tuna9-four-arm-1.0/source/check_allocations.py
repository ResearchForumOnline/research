"""Offline repeat-allocation sensitivity analysis. Requires only Python 3.10+.

This is a retrospective diagnostic. It does not create new observations or
randomize the original experiment. One entire recorded job is indivisible.
"""
import collections, hashlib, itertools, json, math, statistics, sys
from pathlib import Path
from math import pi,cos,sin,floor,fsum,sqrt
root=Path(__file__).resolve().parent
D=root/'data'
assert __debug__
sys.path.insert(0,str(D))
from reconstruct import reconstruct
def read(file):return json.loads((D/(file+'.json')).read_bytes())
def load():
    o=read('observations')
    assert o['protocol']==hashlib.sha256((D/'plan.json').read_bytes()).hexdigest()
    check=reconstruct(o)
    for g,methods in read('expected').items():
        for m,transforms in methods.items():
            for transform,v in transforms.items():
                assert abs(v-check[g][m][transform])<1e-12
    jobs={}
    for item in o['jobs']:
        i,leg,h=item['radius'],item['leg'],item['hist']
        wires=[0,1,2,3,4,5,6,8]
        signs=[1-2*sum(n for s,n in h.items() if s[-1-wires[(i+k)%8]]=='1')/100000 for k in range(8)]
        jobs[i,leg]=(item['circuit_sha256'],signs)
    return jobs

def project(x):
    arms=[complex(x[2*k],x[2*k+1])*(-1j)**k for k in range(4)]
    m=complex(statistics.median(z.real for z in arms),statistics.median(z.imag for z in arms))
    u=m/abs(m) if abs(m)>1e-12 else 0j
    return [v for j in range(4) for v in ((u*1j**j).real,(u*1j**j).imag)]

def scores(jobs,i):
    endpoint,other=('L','U') if i%2 else ('U','L')
    roles=(endpoint,'N0','N1')
    assert len({jobs[i,k][0] for k in roles})==1
    assert jobs[i,other][0]!=jobs[i,endpoint][0]
    theta=[(7-4*i+16*(k//2-k%2))*pi/32 for k in range(8)]
    target=list(map(cos,theta))
    d=pi/36
    lo=[d*floor(t/d) for t in theta]
    a=[sin(l+d-t)/sin(d) for l,t in zip(lo,theta)]
    b=[sin(t-l)/sin(d) for l,t in zip(lo,theta)]
    def mse(y):return fsum((u-v)**2 for u,v in zip(y,target))/8
    for pick in roles:
        # The bracket gets the selected nearest-tick realization and the
        # fixed opposite endpoint. The other two jobs go to the nearest pool.
        N=[(u+v)/2 for u,v in zip(*(jobs[i,k][1] for k in roles if k!=pick))]
        L=jobs[i,pick if endpoint=='L' else 'L'][1]
        U=jobs[i,pick if endpoint=='U' else 'U'][1]
        B=[wl*u+wu*v for wl,wu,u,v in zip(a,b,L,U)]
        yield {'raw':(mse(N),mse(B)), 'unit_median':(mse(project(N)),mse(project(B)))}

def evaluate(trials,ids,transform):
    m=len(ids)
    rows=[[d[transform] for d in trials[i]] for i in ids]
    def pair(assignments):
        x,y=zip(*assignments)
        return sqrt(fsum(x)/m),sqrt(fsum(y)/m)
    planned=pair([row[0] for row in rows])
    gaps=[]
    for allocation in itertools.product(*rows):
        n,b=pair(allocation)
        gaps.append(n-b)
    assert len(gaps)==3**m
    return dict(ids=list(ids),method=transform,original_nearest=planned[0],original_weighted=planned[1],
                gap=planned[0]-planned[1],count=len(gaps),minimum=min(gaps),maximum=max(gaps),
                weighted_lower=sum(g>0 for g in gaps),tied=gaps.count(0))
def main():
    jobs=load()
    tests={i:list(scores(jobs,i)) for i in range(10)}
    config=[('primary',(), 'raw'),('omit_transition',(5,), 'raw'),
            ('later',(4,),'unit_median'),('later_no_transition',(4,5),'unit_median'),
            ('never_constant',(0,4,5,9),'raw'),('never_constant_reconstructed',(0,4,5,9),'unit_median')]
    result={g:evaluate(tests,[i for i in range(10) if i not in omit],how) for g,omit,how in config}
    for tag,segment in [('primary','combined'),('later','remaining')]:
        for key,alg in [('original_nearest','nearest'),('original_weighted','bracket')]:
            assert abs(result[tag][key]-read('matched-controls')[segment][alg][result[tag]['method']]['observed'])<1e-12
    assert abs(result['omit_transition']['gap']-read('audit')['drop_mixed'])<1e-12
    for tag in ['primary','omit_transition','later','later_no_transition','never_constant','never_constant_reconstructed']:
        # A separable bound on the sign for every possible assignment.
        s=result[tag]
        per=[[a[s['method']][0]-a[s['method']][1] for a in tests[i]] for i in s['ids']]
        assert (fsum(map(min,per))>0)==(s['minimum']>0)
        assert (fsum(map(max,per))>0)==(s['maximum']>0)
    return result
if __name__=='__main__':
    results=main()
    if '--check' in sys.argv:
        saved=read('allocation')
        assert results.keys()==saved.keys()
        for k,vals in results.items():
            for name,val in vals.items():
                obs=saved[k][name]
                if isinstance(val,float):assert abs(obs-val)<1e-12
                else:assert obs==val
        print('All allocation ranges and observed scores match the stored results.')
    else:print(json.dumps(results,indent=2))
