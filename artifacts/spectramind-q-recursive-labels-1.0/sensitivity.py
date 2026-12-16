"""Exploratory after the primary analysis. Ten additional partitions and a loss-weight sweep."""
from train import *
def variant(pairs,i):
    def key(j):
        a,b=pairs[j]
        return hashlib.sha256(f'smq-recursion-extra-{i}|{a}|{b}'.encode()).hexdigest()
    x=np.empty(len(pairs),dtype=int)
    for j,row in enumerate(sorted(range(len(pairs)),key=key)):x[row]=j%5
    return x
def run(matrix,out):
    pairs,fold,y=source()
    with np.load(matrix)as data:
        assert data['pairs'].tolist()==list(map(list,pairs))
        h=data['h'].astype(float);z=data['z'].astype(float)
    extra=[['partition','arm','matches','singleton_matches','ambiguous_matches','source_nll']]
    sweep=[['original_weight','round','matches','singleton_matches','ambiguous_matches','source_nll']]
    cur=list(csv.DictReader((out/'curves.csv').read_text().splitlines()))
    for j in range(11):
        design=variant(pairs,j)if j else fold
        held={a:np.full_like(z,np.nan)for a in ARMS}
        for f in range(5):
            test=design==f
            for a,i,w,_ in trajectory(h,z,y,~test,.01):
                if i==6:held[a][test]=z[test]+h[test]@w
        for a,s in held.items():
            assert np.isfinite(s).all()
            result=scores(s,y)[2:]
            extra.append([j,a,*result])
            if not j:
                ref,=[r for r in cur if r['evaluation']=='heldout' and r['arm']==a and r['rate']=='0.01'and r['round']=='6']
                assert result[0]==int(ref['matches']) and abs(float(result[-1])-float(ref['source_nll']))<1e-8
        print('Verified partition',j,flush=True)
    csvout(out/'partitions.csv',extra)
    # Implement the loss interpolation explicitly as a distribution over digits.
    logs={(a,i):np.full_like(z,np.nan)for a in range(11)for i in range(1,7)}
    for f in range(5):
        test=fold==f
        n=y[~test].sum(1,keepdims=True)
        x=h/np.sqrt(np.sum(n*h[~test]**2)/n.sum())
        first=fit(x[~test],z[~test],y[~test],np.zeros((2048,8)),.01,40)
        for j in range(11):
            w=first.copy()
            for i in range(1,7):
                old=(z[~test]+x[~test]@w).argmax(1)
                labels=(j/10)*y[~test]+(1-j/10)*np.eye(8)[old]*n
                w=fit(x[~test],z[~test],labels,w,.01,20)
                logs[j,i][test]=z[test]+x[test]@w
    for (j,i),s in logs.items():
        assert np.isfinite(s).all()
        values=scores(s,y)[2:]
        sweep.append([j/10,i,*values])
        if j in (0,5,10):
            a={0:'replace',5:'half',10:'original'}[j]
            ref,=[r for r in cur if r['evaluation']=='heldout' and r['arm']==a and r['rate']=='0.01'and int(r['round'])==i]
            assert values[0]==int(ref['matches']) and abs(float(values[-1])-float(ref['source_nll']))<1e-8
    csvout(out/'mixture.csv',sweep)
    print('Sensitivity checks complete.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('matrix',type=Path);p.add_argument('out',type=Path)
    run(**vars(p.parse_args()))
