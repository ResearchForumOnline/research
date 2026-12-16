"""Exploratory comparison added after the principal result.
Freeze the post-warm-up teacher for all six rounds at the primary rate.
Same folds, optimizer, steps and moment restarts as the replacement arm.
"""
from train import *
def run(matrix,out):
    pairs,fold,y=source()
    with np.load(matrix,allow_pickle=False) as data:
        assert data['pairs'].tolist()==list(map(list,pairs))
        h=data['h'].astype(float);z=data['z'].astype(float)
    rows=[['evaluation','round','matches','singleton_matches','ambiguous_matches','source_nll','different_keys_from_recursive','nll_minus_recursive']]
    allp=[['evaluation','a','b','test_fold']+['fixed'+str(i)for i in range(1,7)]]
    pred=list(csv.DictReader((out/'predictions.csv').read_text().splitlines()))
    curve=list(csv.DictReader((out/'curves.csv').read_text().splitlines()))
    for scope in ['heldout','whole']:
        frozen=np.full((6,*z.shape),np.nan)
        for f in (range(5)if scope=='heldout'else[-1]):
            train=fold!=f
            test=~train if f>=0 else train
            n=y[train].sum(1,keepdims=True)
            scale=np.sqrt((n*h[train]**2).sum()/n.sum())
            x=h/scale
            w=fit(x[train],z[train],y[train],np.zeros((2048,8)),.01,40)
            hard=np.eye(8)[(z[train]+x[train]@w).argmax(1)]*n
            for i in range(6):
                w=fit(x[train],z[train],hard,w,.01,20)
                frozen[i,test]=z[test]+x[test]@w
        assert np.isfinite(frozen).all()
        refs=[r for r in pred if r['rate']=='0.01'and r['evaluation']==scope]
        assert pairs==[(int(r['a']),int(r['b']))for r in refs]
        for i,logits in enumerate(frozen,1):
            old,=[r for r in curve if r['rate']=='0.01'and r['arm']=='replace' and r['round']==str(i)and r['evaluation']==scope]
            changes=int(np.sum(logits.argmax(1)+1!=np.array([int(r['replace'+str(i)])for r in refs])))
            results=scores(logits,y)[2:]
            gap=float(results[-1])-float(old['source_nll'])
            if i==1:assert changes==0 and abs(gap)<1e-8
            rows.append([scope,i,*results,changes,f'{gap:.9f}'])
        for j,pair in enumerate(pairs):
            allp.append([scope,*pair,fold[j] if scope=='heldout'else'',*(frozen[:,j].argmax(1)+1)])
    csvout(out/'fixed_teacher.csv',rows)
    csvout(out/'fixed_choices.csv',allp)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('matrix',type=Path);p.add_argument('out',type=Path)
    run(**vars(p.parse_args()))
