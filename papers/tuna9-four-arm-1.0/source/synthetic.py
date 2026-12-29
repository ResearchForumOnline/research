"""Synthetic stress cases. All arrays are generated locally. No QPU observations consumed."""
import numpy as np
from pathlib import Path
import math,json
root=Path(__file__).resolve().parent
assert root.drive=='F:' and __debug__
angles=(2*np.arange(32)-31)*math.pi/32
turn=np.arange(4)*math.pi/2
def forward(t):
    return np.stack([np.cos(t[...,None]+turn),np.sin(t[...,None]+turn)],axis=-1)
truth=forward(angles)
def collapse(obs):
    undo=(obs[...,0]+1j*obs[...,1])*((-1j)**np.arange(4))
    center=undo.mean(axis=-1)
    mid=np.median(undo.real,axis=-1)+1j*np.median(undo.imag,axis=-1)
    return dict(raw=obs,mean=rotate(center),median=rotate(mid),unit_median=rotate(mid/np.maximum(1e-12,np.abs(mid))))
def rotate(z):
    y=z[...,None]*(1j**np.arange(4))
    return np.stack([y.real,y.imag],axis=-1)
# Exhaustively replace any one, two or three axes by either saturated value.
from itertools import product,combinations
def fault(k):
    measures={}
    for selected in combinations(range(8),k):
        for values in product([-1,1],repeat=k):
            rows=truth.reshape(32,8).copy()
            rows[:,selected]=values
            for method,r in collapse(rows.reshape(32,4,2)).items():
                measures.setdefault(method,[]).extend(np.sqrt(((r-truth)**2).mean(axis=(-1,-2))).tolist())
    return {m:dict(scenarios=len(d),recovered=sum(x<1e-12 for x in d),worst=max(d),mean=float(np.mean(d))) for m,d in measures.items()}
def stats(obs):
    d=np.sqrt(((obs-truth[None,:,:,:])**2).mean(axis=(-2,-1)))
    return dict(rmse=float(np.sqrt(np.mean(d*d))),median=float(np.median(d)),p95=float(np.quantile(d,.95)),worst=float(d.max()))
def noisy(rng,model,reps):
    rad=angles[:,None,None]+turn[None,:,None]-np.array([0,math.pi/2])
    step=math.pi/36
    lo=np.floor(rad/step)*step
    hi=lo+step
    n=np.rint(rad/step)*step
    jitter=0.0
    if model=='phase_offset_7deg':jitter=math.radians(7)
    readings=[]
    for v in [n,lo,hi,n]:
        probs=np.broadcast_to((1-np.cos(v+jitter))/2,(reps,32,4,2)).copy()
        if model in ('readout_2pct','readout_2pct_and_one_fixed'):
            probs=.02+.96*probs
        if model in ('one_fixed','readout_2pct_and_one_fixed','two_fixed'):
            probs[:,:,0,0]=1
        if model=='two_fixed':probs[:,:,1,1]=0
        if model=='uniform_gain_092':
            probs=.5+.92*(probs-.5)
        readings.append(1-2*rng.binomial(100000,probs)/100000)
    near=(readings[0]+readings[-1])/2
    bracket=(np.sin(hi-rad)*readings[1]+np.sin(rad-lo)*readings[2])/np.sin(step)
    return {schedule:{k:stats(q) for k,q in collapse(arr).items()} for schedule,arr in [('nearest',near),('bracket',bracket)]}
if __name__=='__main__':
    assert all(np.max(np.abs(p-truth))<1e-12 for p in collapse(truth).values())
    exact={k:fault(k) for k in range(4)}
    assert exact[1]['unit_median']['recovered']==512
    assert exact[2]['unit_median']['recovered']<exact[2]['unit_median']['scenarios']
    rng=np.random.default_rng(1261229)
    reps=256
    out=dict(description='Synthetic independent single-axis binomial counts at 32 phases, no curve fit. Correlated faults can be much worse than this simplification. Do not count any as physical shots.',seed=1261229,replications=reps,exact=exact)
    out['noise']={k:noisy(rng,k,reps) for k in ['ideal','one_fixed','two_fixed','readout_2pct','readout_2pct_and_one_fixed','uniform_gain_092','phase_offset_7deg']}
    for k,item in exact.items():
        r=item['unit_median'];print(k,r['recovered'],'/',r['scenarios'],'exact')
    for m,v in out['noise'].items():
        print(m,'bracket',*[round(v['bracket'][i]['rmse'],5) for i in ('raw','mean','median','unit_median')])
    (root/'synthetic-controls.json').write_text(json.dumps(out,indent=2,allow_nan=False))
