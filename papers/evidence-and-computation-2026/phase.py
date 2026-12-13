"""Paper 01. Paired repeated outer folds with inner model selection. Python 3.12, NumPy."""
from pathlib import Path
import csv, hashlib, urllib.request
import numpy as np
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
DATA.mkdir(exist_ok=True)
SOURCE='https://raw.githubusercontent.com/scikit-learn/scikit-learn/1.6.1/sklearn/datasets/data/'
HASHES={'iris.csv':'f13ffa8fdd56fd8e6c8d16d4081a3fbd3114bcd0aae4256c43205169cd9d1449',
        'wine_data.csv':'10e8a802908b34f86e5da8ce962f3c806694bc98450a18f61851af59f324bede'}
def get(name):
    p=DATA/name
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(SOURCE+name,timeout=30).read())
    b=p.read_bytes().replace(b'\r\n',b'\n').rstrip(b'\n')+b'\n'
    assert hashlib.sha256(b).hexdigest()==HASHES[name]
    a=np.loadtxt(p,delimiter=',',skiprows=1)
    return a[:,:-1],a[:,-1].astype(int)

def folds(y,k,rng):
    parts=[np.array_split(rng.permutation(np.where(y==c)[0]),k) for c in np.unique(y)]
    return [np.concatenate(z) for z in zip(*parts)]

def features(z,kind,w):
    if kind=='linear': return z
    if kind=='quadratic': return np.hstack([z,w*z*z])
    if kind=='amplitude': return np.exp(-w*z*z)
    c,s=np.cos(w*z),np.sin(w*z)
    if kind=='cosine': return c
    if kind=='sine': return s
    if kind=='phase': return np.hstack([c,s])
    if kind=='damped':
        a=np.exp(-0.25*z*z)
        return np.hstack([a*c,a*s])
    raise ValueError(kind)

def predict(x,y,tr,te,kind,w,reg):
    a=x[tr]; scale=a.std(0); z=(x-a.mean(0))/np.where(scale>0,scale,1)
    Y=np.eye(3)[y[tr]]; mean=Y.mean(0); target=Y-mean
    if kind=='rbf':
        def k(b):
            return np.exp(-w*((z[b,None,:]-z[None,tr,:])**2).mean(2))
        K=k(tr); B=k(te)
        def center(M,ref):
            return M-M.mean(1,keepdims=True)-ref.mean(0)+ref.mean()
        B=center(B,K)
        K=center(K,K)
        pred=mean+B@np.linalg.solve(K+reg*np.eye(len(tr)),target)
    else:
        F=features(z,kind,w)
        F=(F-F[tr].mean(0))/np.sqrt(z.shape[1])
        T=F[tr]
        pred=mean+F[te]@np.linalg.solve(T.T@T+reg*np.eye(T.shape[1]),T.T@target)
    return pred.argmax(1)

def run():
    rows=[]
    for name in HASHES:
        x,y=get(name)
        for rep in range(10):
            rng=np.random.default_rng(3000+rep)
            for j,te in enumerate(folds(y,5,rng)):
                tr=np.setdiff1d(np.arange(len(y)),te)
                va=tr[folds(y[tr],4,rng)[0]]; fit=np.setdiff1d(tr,va)
                for kind in ['linear','quadratic','amplitude','cosine','sine','phase','damped','rbf']:
                    opts=[]
                    for w in ([1.] if kind=='linear' else [.25,.5,1.,2.]):
                        for reg in [.001,.1,1.]:
                            score=int(sum(predict(x,y,fit,va,kind,w,reg)==y[va]))
                            opts.append((score,w,reg))
                    _,w,reg=max(opts,key=lambda a:a[0])
                    yy=predict(x,y,tr,te,kind,w,reg)
                    rows.append((name,rep,j,kind,w,reg,int(sum(yy==y[te])),len(te)))
    with (DATA/'folds.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('dataset repeat fold model scale penalty correct total'.split()); writer.writerows(rows)
    for name in HASHES:
        scores={}
        for model in dict.fromkeys(r[3] for r in rows):
            a=np.array([[r[-2],r[-1]] for r in rows if r[0]==name and r[3]==model])
            b=a.reshape(10,5,2).sum(1); scores[model]=b[:,0]
            print(name,model,a.sum(0),np.round(100*b[:,0]/b[:,1],2))
        for m in ['phase','damped']:
            for ref in ['linear','rbf']:
                delta=scores[m]-scores[ref]
                print(m,ref,'wins ties losses',sum(delta>0),sum(delta==0),sum(delta<0))
if __name__=='__main__': run()
