"""Offline read-only audit of the saved histograms. No account, API, GPU or new jobs.
Run from source/ with python -I -B analysis.py. Requires NumPy. Results go to stdout.
"""
from pathlib import Path
import json,hashlib,math,sys
import numpy as np
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
sys.path.insert(0,str(DATA))
import reconstruct
assert __debug__
def read(n):return json.loads((DATA/(n+'.json')).read_bytes())
def verify(x,y,tol=1e-12):
    if not np.allclose(x,y,rtol=0,atol=tol):raise AssertionError((x,y))
N=100000
grid=math.pi/36
wires=[0,1,2,3,4,5,6,8]
plan=read('plan')
obs=read('observations')
assert hashlib.sha256((DATA/'plan.json').read_bytes()).hexdigest()==obs['protocol']
ref=read('scores')
checks=read('crosscheck')
controls=read('matched-controls')
bits=np.arange(8)
ar=np.arange(4)
idx=np.arange(10)
phi=(7-4*idx[:,None]+16*(bits//2-bits%2))*math.pi/32
lo=np.floor(phi/grid)*grid
hi=lo+grid
near=np.rint(phi/grid)*grid
a=np.sin(hi-phi)/math.sin(grid)
b=np.sin(phi-lo)/math.sin(grid)
truth=np.cos(phi)
verify(truth,a*np.cos(lo)+b*np.cos(hi))
def est(x):
    return {'nearest':(x['N0']+x['N1'])*.5,'bracket':a*x['L']+b*x['U']}
def unit(z):
    return np.divide(z,abs(z),out=np.zeros_like(z),where=abs(z)>1e-12)
def stats(data):
    z=(data[...,::2]+1j*data[...,1::2])*(-1j)**ar
    mean=z.mean(-1,keepdims=True)
    med=np.median(z.real,axis=-1,keepdims=True)+1j*np.median(z.imag,axis=-1,keepdims=True)
    return {'raw':z,'each_unit':unit(z),'mean':mean,'unit_mean':unit(mean),
            'median':med,'unit_median':unit(med)}
def mse(z):
    return (abs(z-np.exp(1j*phi[:,0,None]))**2).mean(axis=-1)/2
def read_observations():
    hist={k:{} for k in ('hardware','cpu','rtx','gpu')}
    cpu=read('cpu-sim-counts')
    for line,job in zip(obs['jobs'],plan['jobs'],strict=True):
        i,leg=job['radius'],job['leg']
        assert line['circuit_sha256']==job['sha256']
        assert (i,leg)==(line['radius'],line['leg'])
        hist['hardware'][i,leg]=line['hist']
        hist['cpu'][i,leg]=cpu[job['label']]
        verify([t['q'] for t in job['targets']],[wires[(i+j)%8] for j in bits])
        verify([t['theta'] for t in job['targets']],phi[i])
    for key in ('gpu','rtx'):
        gpu=read(key)
        assert gpu['shots']==4000000 and gpu['seed']==261229
        for i in range(10):
            for j,l in enumerate(('N0','L','U','N1')):
                line=gpu['histograms'][4*i+j]
                assert len(line)==256
                hist[key][i,l]={format(sum(((state>>k)&1)<<wires[(i+k)%8] for k in range(8)),'09b'):f
                               for state,f in enumerate(line) if f}
    return hist
def samples(source,reps=0):
    out={l:np.zeros((reps+1,10,8),float) for l in ('N0','N1','L','U')}
    rng=np.random.default_rng(2912033)
    for job in plan['jobs']:
        i,l=job['radius'],job['leg']
        h=source[i,l]
        keys=sorted(h)
        assert all(type(v)==int and v>=0 for v in h.values())
        assert all(len(s)==9 and not set(s)-set('01') for s in keys)
        counts=np.array([h[k] for k in keys],np.int64)
        signs=np.array([[1-2*int(s[-1-wires[(i+j)%8]]) for j in range(8)] for s in keys],float)
        assert counts.sum()==N
        out[l][0,i]=counts@signs/N
        for start in range(0,reps,128):
            n=min(reps-start,128)
            draw=rng.multinomial(N,counts/N,size=n)
            out[l][1+start:1+start+n,i]=draw@signs/N
    return out
def audit():
    physical=reconstruct.reconstruct(obs)
    expected=read('expected')
    for g in physical:
        for m in physical[g]:
            for k,num in physical[g][m].items():verify(num,expected[g][m][k])
    results={}
    hist=read_observations()
    for source,table in hist.items():
        assert len(table)==40
        reps=2500 if source=='hardware' else 0
        fit=est(samples(table,reps))
        results[source]={}
        err={}
        for method,pred in fit.items():
            verify(pred[0],np.array([row[method] for row in ref[source]['rows']]).reshape(10,8))
            e=pred[0]-truth
            verify(np.sqrt(np.mean(e*e)),ref[source]['complete_blocks'][method]['rmse'])
            verify(np.mean(abs(e)),ref[source]['complete_blocks'][method]['mae'])
            results[source][method]=float(np.sqrt(np.mean(e*e)))
            fits=stats(pred)
            err[method]={key:mse(z) for key,z in fits.items()}
            for row in checks[source]:
                if row['method']==method:
                    i=row['radius']
                    verify(abs(fits['unit_median'][0,i,0]-complex(row['re'],row['im'])),0)
                    verify(np.sqrt(err[method]['unit_median'][0,i]),row['rmse'])
        if source!='hardware':continue
        gap={}
        for group,mask in [('combined',idx>=0),('remaining',idx!=4)]:
            gaps={}
            for transform in err['nearest']:
                pair=[]
                for method in ('nearest','bracket'):
                    rms=np.sqrt(err[method][transform][:,mask].mean(-1))
                    pair.append(rms)
                    saved=controls[group][method][transform]
                    verify(rms[0],saved['observed'])
                    verify(np.quantile(rms[1:],[.025,.975]),saved['shot_resample_95'])
                dif=pair[0]-pair[1]
                gaps[transform]=[float(dif[0]),*np.quantile(dif[1:],[.025,.975]).tolist()]
            gap[group]=gaps
        results['shot_gap']=gap
        terms=(fit['nearest'][0]-truth)**2-(fit['bracket'][0]-truth)**2
        results['SSE_difference']=float(terms.sum())
        results['one_coordinate_difference']=float(terms[5,3])
        results['one_coordinate_share']=float(terms[5,3]/terms.sum())
        results['max_overshoot']=float(np.max(abs(fit['bracket'][0]))-1)
        results['radius_pairs']={}
        for variant in ['raw','unit_median']:
            delta=err['nearest'][variant][0]-err['bracket'][variant][0]
            results['radius_pairs'][variant]=[int((delta>0).sum()),int((delta[idx!=4]>0).sum())]
        results['drop_mixed']=float(np.sqrt(err['nearest']['raw'][0,idx!=5].mean())-np.sqrt(err['bracket']['raw'][0,idx!=5].mean()))
        sat=[sum(v for name,v in h.items() if name[-1]=='1') for h in table.values()]
        assert sat[:15]==[N]*15 and all(0<n<N for n in sat[15:])
        results['first_variable_ones']=sat[15]
        results['unique_circuits']=len({j['sha256'] for j in plan['jobs']})
        for i in range(10):
            hashes={j['leg']:j['sha256'] for j in plan['jobs'] if j['radius']==i}
            assert hashes['N0']==hashes['N1']==hashes['L' if i%2 else 'U'] and hashes['L']!=hashes['U']
    theory={'nearest':np.sqrt(np.mean((np.cos(near)-truth)**2+np.sin(near)**2/(2*N))),
            'bracket':np.sqrt(np.mean((a**2*np.sin(lo)**2+b**2*np.sin(hi)**2)/N))}
    for key,y in theory.items():verify(float(y),ref['cpu']['expected_'+key+'_rmse'])
    results['root_expected_mse']={k:float(n) for k,n in theory.items()}
    return results
if __name__=='__main__':print(json.dumps(audit(),indent=2))
