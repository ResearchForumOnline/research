"""Replay the primary fits with 512 explicit examples, without importing train.py."""
import csv, hashlib, os, sys
from itertools import product
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import numpy as np

matrix,folder=map(Path,sys.argv[1:])
def load(name):
    with (folder/(name+'.csv')).open(encoding='utf-8',newline='') as f:
        return [x for x in csv.DictReader(f) if float(x.get('rate',.01))==.01]
def k(row):
    return int(row['a']),int(row['b'])
with np.load(matrix,allow_pickle=False) as z:
    a={tuple(int(v)for v in row):j for j,row in enumerate(z['pairs'])}
    triples=list(product(range(1,9),repeat=3))
    keys=[(q*e,q*t) for e,t,q in triples]
    take=[a[x] for x in keys]
    raw=z['h'][take].astype('d')
    bias=z['z'][take].astype('d').T
    other=z['other_max'][take]
assert len(a)==422 and set(a)==set(keys)
def hashed(p):
    return hashlib.sha256(('smq-recursion-v1|%d|%d'%p).encode('ascii')).digest()
assign={pair:i%5 for i,pair in enumerate(sorted(set(keys),key=hashed))}
folds=np.array([assign[p]for p in keys])
target=np.array([q-1 for _,_,q in triples])
identity=np.identity(8)
actual=identity[:,target]
out={}
schedule_rows=load('schedules')
routes={r['schedule'] for r in schedule_rows}
assert len(routes)==20 and len(schedule_rows)==120
timing={(seq,i):np.full_like(bias,np.nan)for seq in routes for i in range(1,7)}
def dist(score):
    return score-np.logaddexp.reduce(score,axis=0)
def updates(start,labels,n):
    u=start.copy()
    m,v=0.,0.
    innovation=labels[:,fit]
    for step in range(1,n+1):
        residual=innovation-np.exp(dist(train_base+u@learn.T))
        direction=residual@learn/len(learn)
        m=m+(direction-m)*.1
        v=v+(np.square(direction)-v)*.001
        size=.01/(1-.9**step)
        u+=m*size/(1e-8+np.sqrt(v/(1-.999**step)))
    return u
def checkpt(label,w):
    score=bias+w@x.T
    dest=out.setdefault((scope,label),np.full_like(score,np.nan))
    assert np.isnan(dest[:,test]).all()
    dest[:,test]=score[:,test]
    return score.argmax(axis=0)
for f in range(-1,5):
    scope='heldout'if f>=0 else'whole'
    fit=folds!=f
    test=(~fit if f>=0 else fit)
    if f>=0:assert not (set(np.array(take)[fit]) & set(np.array(take)[test]))
    x=raw/(np.linalg.norm(raw[fit])/np.sqrt(fit.sum()))
    learn,train_base=x[fit],bias[:,fit]
    zero=np.zeros((8,2048))
    checkpt('base-1',zero)
    start=updates(zero,actual,40)
    initial=checkpt('warm0',start)
    for name,share in [('original',1.),('half',.5),('replace',0.),('fixed',0.)]:
        w,last=start,initial
        for i in range(1,7):
            pseudo=identity[:,initial if name=='fixed' else last]
            w=updates(w,share*actual+(1-share)*pseudo,20)
            last=checkpt(name+str(i),w)
    if f>=0:
        # Explicit rows. Share a prefix only when its entire label history is the same.
        paths={'':(start,initial)}
        for seq in sorted(routes):
            for i in range(1,7):
                step=seq[:i]
                if step not in paths:
                    w,prior=paths[step[:-1]]
                    w=updates(w,actual if step[-1]=='O' else identity[:,prior],20)
                    paths[step]=(w,(bias+w@x.T).argmax(axis=0))
                w,_=paths[step]
                timing[seq,i][:,test]=bias[:,test]+w@x[test].T
for r in schedule_rows:
    v=timing[r['schedule'],int(r['round'])]
    assert np.isfinite(v).all()
    assert int((v.argmax(axis=0)==target).sum())==int(r['matches'])
    assert abs(dist(v)[target,np.arange(512)].mean()+float(r['source_nll']))<2e-7
print('Verified all 120 schedule and round scores.')
expected={(r['evaluation'],r['arm']+r['round']):r for r in load('curves')}
expected.update({(r['evaluation'],'fixed'+r['round']):r for r in load('fixed_teacher')})
assert set(expected)==set(out) and len(out)==52
examples=load('examples')
ref={}
for name in ('predictions','fixed_choices'):
    for row in load(name):
        ref.setdefault((row['evaluation'],k(row)),{}).update(row)
gap=[]
for (scope,label),scores in out.items():
    assert np.isfinite(scores).all()
    row=expected[scope,label]
    choice=scores.argmax(axis=0)
    assert np.array_equal(choice+1,[int(ref[scope,p][label])for p in keys]),(scope,label)
    assert int((choice==target).sum())==int(row['matches'])
    ll=dist(scores)
    gap.append(abs(float(row['source_nll'])+ll[target,np.arange(512)].mean()))
    if 'unconstrained_matches'in row:
        assert int(((choice==target)&(scores.max(axis=0)>other)).sum())==int(row['unconstrained_matches'])
    for e in examples:
        if (scope,label)==(e['evaluation'],e['arm']+e['round']):
            calc=np.exp(ll[:,keys.index(k(e))])
            np.testing.assert_allclose(calc,[float(e['p'+str(j)])for j in range(1,9)],atol=2e-7,rtol=0)
assert max(gap)<2e-7
print('Verified',len(out)*512,'source-row choices across',len(out),'score tables, including the fixed teacher.')
print('Largest mean loss gap versus printed CSV:',max(gap))
