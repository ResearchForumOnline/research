"""SpectraMind Q selective output-layer fine-tuning and paired evaluation.
Only NumPy is required to replay the public experiment from qke_base.npz.
The reserved --private option reads the owner's local retention cache and
writes aggregate scores only. It is unnecessary for the public experiment.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
from pathlib import Path
import hashlib,json,csv,io,argparse,itertools
import numpy as np
from collections import defaultdict

ARMS=['original','half','replace']
RATES=[0.005,0.010,0.020]
R=6
def keyfold(a,b):
    return hashlib.sha256(f'smq-recursion-v1|{a}|{b}'.encode()).hexdigest()
def source():
    d=defaultdict(list)
    for q,i,j in itertools.product(range(1,9),repeat=3):d[q*i,q*j].append(q)
    pairs=sorted(d)
    fold={p:i%5 for i,p in enumerate(sorted(pairs,key=lambda p:keyfold(*p)))}
    y=np.array([[int(q in d[p])for q in range(1,9)]for p in pairs],dtype=np.float64)
    assert y.sum()==512 and len(y)==422 and (y.sum(1)==1).sum()==350
    return pairs,np.array([fold[p]for p in pairs]),y
def lsm(logits):
    shift=logits-logits.max(1,keepdims=True)
    return shift-np.log(np.exp(shift).sum(1,keepdims=True))
def lossgrad(x,z,y,w):
    lp=lsm(z+x@w)
    resid=np.exp(lp)*y.sum(1,keepdims=True)-y
    return -(lp*y).sum()/y.sum(),(x.T@resid)/y.sum()
def fit(x,z,y,w,lr,steps):
    w=w.copy()
    first=np.zeros_like(w)
    second=np.zeros_like(w)
    for i in range(1,steps+1):
        value,g=lossgrad(x,z,y,w)
        first=.9*first+.1*g
        second=.999*second+.001*(g*g)
        w-=lr*(first/(1-.9**i))/(np.sqrt(second/(1-.999**i))+1e-8)
    assert np.isfinite(w).all()
    return w
def check_gradient():
    rng=np.random.default_rng(20261216)
    x=rng.normal(size=(9,7));z=rng.normal(size=(9,8))
    y=np.eye(8)[rng.integers(8,size=9)]+np.eye(8)[rng.integers(8,size=9)]
    w=rng.normal(size=(7,8));v=rng.normal(size=w.shape)
    f,g=lossgrad(x,z,y,w)
    e=1e-5
    fd=(lossgrad(x,z,y,w+e*v)[0]-lossgrad(x,z,y,w-e*v)[0])/(2*e)
    assert abs(fd-(g*v).sum())<1e-8
    rep=np.repeat(np.arange(len(y)),y.sum(1).astype(int))
    exact=np.eye(8)[np.repeat(np.arange(y.size)%8,y.ravel().astype(int))]
    f2,g2=lossgrad(x[rep],z[rep],exact,w)
    assert np.allclose(g,g2,atol=1e-12) and abs(f-f2)<1e-12
def scores(log,y):
    preds=log.argmax(1)
    n=y.sum(1)
    hit=y[np.arange(len(y)),preds]
    return [len(y),int(n.sum()),int(hit.sum()),int(hit[n==1].sum()),int(hit[n>1].sum()),
            f'{-(lsm(log)*y).sum()/n.sum():.9f}']
def markers():
    yield 'base',-1
    yield 'warm',0
    for a in ARMS:
        for i in range(1,R+1):yield a,i
def trajectory(h,z,y,train,rate):
    x=h[train]
    labels=y[train]
    base=z[train]
    n=labels.sum(1,keepdims=True)
    scale=float(np.sqrt((x*x*n).sum()/n.sum()))
    assert scale>0
    x=x/scale
    start=np.zeros((h.shape[1],8))
    yield 'base',-1,start,None
    warm=fit(x,base,labels,start,rate,40)
    yield 'warm',0,warm/scale,None
    for a in ARMS:
        w=warm.copy()
        for i in range(1,R+1):
            prev=(base+x@w).argmax(1)
            pseudo=np.eye(8)[prev]*n
            target={'original':labels,'half':(labels+pseudo)/2,'replace':pseudo}[a]
            w=fit(x,base,target,w,rate,20)
            yield a,i,w/scale,prev

def csvout(path,rows):
    buf=io.StringIO()
    csv.writer(buf,lineterminator='\n').writerows(rows)
    path.write_bytes(buf.getvalue().encode())
def retention(src):
    ids=np.load(src/'digits.npy')
    assert list(ids)==list(range(16,24))
    result={}
    for split,n in [('train',370),('dev',28)]:
        rows=[]
        for i in range(n):
            with np.load(src/f'{split}-{i:03d}.npz')as r:
                rows.append({k:r[k]for k in ['h','digit','target','actual','top','mx','lse']})
        data={k:np.concatenate([r[k] for r in rows])for k in rows[0]}
        result[split]=data,n
    return result
def full(data,w):
    digit=data['digit'].astype(np.float64)+data['h']@w
    y=data['target']; ix=y-16
    truth=data['actual'].astype(np.float64)
    mask=(ix>=0)&(ix<8)
    truth[mask]=digit[np.where(mask)[0],ix[mask]]
    # Max and log-sum-exp over all non-digit logits stay fixed.
    j=digit.argmax(1)
    pred=np.where(digit.max(1)>data['mx'],j+16,data['top'])
    denom=np.logaddexp(data['lse'],np.logaddexp.reduce(digit,axis=1))
    return [len(y),int((pred==y).sum()),int(mask.sum()),int((pred[mask]==y[mask]).sum()),f'{(denom-truth).mean():.9f}']

def analyze(matrix,out,private=None,weights=None):
    check_gradient()
    out.mkdir(parents=True,exist_ok=True)
    pairs,fold,y=source()
    with np.load(matrix,allow_pickle=False)as f:
        assert f['pairs'].tolist()==[list(p)for p in pairs]
        h=f['h'].astype(np.float64);z=f['z'].astype(np.float64)
        other=f['other_max'].copy()
    assert h.shape==(422,2048) and z.shape==(422,8)
    rows=[['rate','evaluation','arm','round','keys','rows','matches','singleton_matches','ambiguous_matches','source_nll','previous_choice_matches','unconstrained_matches']]
    predictions=[['rate','evaluation','a','b','test_fold','original_digits']+[a+str(i) for a,i in markers()]]
    paired=[['rate','evaluation','round','arm','comparison','gain','loss','net','same_correct','same_wrong','net_pp']]
    folds=[['rate','fold','arm','round','keys','rows','matches','singleton_matches','ambiguous_matches','source_nll','fit_rows','fit_previous_matches']]
    rtable=[['source','records','arm','round','tokens','top1','target_1to8','top1_1to8','mean_nll']]
    pri=retention(private) if private else {}
    if weights:weights.mkdir(exist_ok=True,parents=True)
    for rate in RATES:
        held={k:np.full_like(z,np.nan)for k in markers()}
        whole={}
        always={}
        for f in [-1,0,1,2,3,4]:
            train=fold!=f
            test=np.ones(len(y),bool)if f==-1 else ~train
            assert f==-1 or not np.any(train & test)
            for a,i,w,prev in trajectory(h,z,y,train,rate):
                s=z+h@w
                n=y[train].sum(1)
                agree='' if prev is None else int(n[s[train].argmax(1)==prev].sum())
                if f==-1:
                    whole[a,i]=s
                    always[a,i]=agree
                    if rate==0.01:
                        if weights:np.save(weights/f'{a}{i}.npy',w)
                        for split,(dat,total) in pri.items():
                            rtable.append([split,total,a,i,*full(dat,w)])
                else:
                    assert np.isnan(held[a,i][test]).all()
                    held[a,i][test]=s[test]
                    folds.append([rate,f,a,i,*scores(s[test],y[test]),int(n.sum()),agree])
        for scope,batch in [('heldout',held),('whole',whole)]:
            right={}
            for (a,i),s in batch.items():
                assert np.isfinite(s).all()
                pred=s.argmax(1)
                right[a,i]=np.eye(8,dtype=bool)[pred]&y.astype(bool)
                unrestricted=int((right[a,i].sum(1)*(s.max(1)>other)).sum())
                rows.append([rate,scope,a,i,*scores(s,y),always[a,i] if scope=='whole'else '',unrestricted])
            for idx,(a,b) in enumerate(pairs):
                predictions.append([rate,scope,a,b,fold[idx]if scope=='heldout'else '', ''.join(str(q+1) for q in np.where(y[idx])[0]),
                                 *[int(batch[k][idx].argmax()+1)for k in markers()]])
            for i in range(1,R+1):
                for a in ARMS:
                    for comp in ['original','warm']:
                        if a==comp:continue
                        u=right[a,i];v=right[comp,i if comp=='original' else 0]
                        gain=int((u&~v).sum());loss=int((~u&v).sum());both=int((u&v).sum())
                        paired.append([rate,scope,i,a,comp,gain,loss,gain-loss,both,512-gain-loss-both,(gain-loss)*100/512])
        print('Finished',rate,flush=True)
    for name,table in [('curves',rows),('predictions',predictions),('paired',paired),('folds',folds)]:
        csvout(out/(name+'.csv'),table)
    if private:csvout(out/'retention.csv',rtable)
    print('Gradient check and grouped/expanded loss equivalence passed.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('matrix',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--private',type=Path);p.add_argument('--weights',type=Path)
    analyze(**vars(p.parse_args()))
