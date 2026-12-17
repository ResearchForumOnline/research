"""Exact-cut CZ bound, numerical audit of both sides and the endpoint.

Order of rows and columns is b,a as in the experiment. The operator Schmidt
rank is the ordinary rank after rearranging (b,a,b',a') to (a,a',b,b').
Counts and spectra are for the ideal matrices, not hardware observables.
"""
from pathlib import Path
import csv, json
import numpy as np
from design import entries, bright, physical, Operator, circuit, err, reference, PHI, qasm
def spectrum(u):
    arr=u.reshape(2,2,2,2).transpose(1,3,0,2).reshape(4,4)
    return np.linalg.svd(arr,compute_uv=False)
def U(ops):
    return Operator(circuit(ops)).data
def audit():
    W=U(bright())
    d=U(physical(entries('direct')))
    ref=reference('pair')
    assert err(d,ref)<1e-12
    assert (spectrum(d)>1e-10).sum()==2
    def check(angle,ops):
        cut=ops.index(('barrier',))
        f,g=U(ops[:cut]),U(ops[cut+1:])
        X=np.array([[0,np.exp(-1j*angle)],[np.exp(1j*angle),0]])
        C=np.kron(-1j*X,np.diag([1.,0.]))+np.kron(np.eye(2),np.diag([0.,1.]))
        assert err(f,C@W)<1e-12 and err(g,W@C)<1e-12
        assert err(g@f,ref)<1e-12
        assert sum(o[0]=='CZ' for o in ops[:cut])==sum(o[0]=='CZ' for o in ops[cut+1:])==2
        for u in (f,g):
            assert min(spectrum(u))>1e-9
        return f,g
    output=[]
    cases=[('analytic',PHI,entries('pair'))]
    cases += [(f'{i} deg',np.deg2rad(i),physical(entries('pair',axis=np.deg2rad(i)))) for i in range(-180,180,5)]
    for label,angle,ops in cases:
        f,g=check(angle,ops)
        for name,u in [('first',f),('second',g),('combined',g@f),('direct',d)]:
            s=spectrum(u)
            output.append([label,name,(s>1e-10).sum()]+list(np.round(s,12)))
    plan=json.loads(Path('manifest.json').read_text())|json.loads(Path('isolated.json').read_text())
    count=0
    for label,m in plan.items():
        if 'pair' in m['arms']:
            assert Path('circuits',label+'.cq').read_bytes()==qasm(m['arms'],m['edges'],m['state']).encode('ascii')
            count+=1
    assert count==40
    Path('tables').mkdir(exist_ok=True)
    with Path('tables/ranks.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['angle','map','rank','s1','s2','s3','s4'])
        w.writerows(output)
    print('Rank and factorization OK. Analytic axis and all 72 distinct grid axes.',count,'submitted Pair circuits checked.')
    for r in output[:4]:print(*r)
if __name__=='__main__':audit()
