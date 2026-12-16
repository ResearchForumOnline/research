"""Secondary, post-protocol diagnostic. Separate valid-set mass from within-set skew."""
from train import *
def compute(matrix,out):
    pairs,fold,y=source()
    with np.load(matrix,allow_pickle=False)as m:
        assert m['pairs'].tolist()==list(map(list,pairs))
        h=m['h'].astype(float)
        z=m['z'].astype(float)
    rows=[['evaluation','arm','round','entropy_floor','outside_cost','within_cost','nll','nll_singletons','nll_ambiguous','mean_valid_mass','max_digit_confidence']]
    examples=[['evaluation','arm','round','a','b','valid']+['p'+str(j)for j in range(1,9)]]
    # These four keys are also used for the separate adapter deployment check.
    focus=[(1,1),(6,6),(6,12),(64,64)]
    scores0=list(csv.DictReader((out/'curves.csv').read_text().splitlines()))
    held={k:np.full_like(z,np.nan)for k in markers()};whole={}
    for f in range(-1,5):
        for a,i,w,prev in trajectory(h,z,y,fold!=f,.01):
            pred=z+h@w
            if f<0:whole[a,i]=pred
            else:held[a,i][fold==f]=pred[fold==f]
    n=y.sum(1)
    floor=np.average(np.log(n),weights=n)
    for scope,group in [('heldout',held),('whole',whole)]:
        for (a,i),s in group.items():
            lp=lsm(s);p=np.exp(lp)
            good=(y*p).sum(1)
            ll=-(y*lp).sum(1)/n
            outside=-np.log(good)
            within=ll-np.log(n)-outside
            avg=lambda v:float(np.average(v,weights=n))
            nll=avg(ll)
            assert within.min()>-1e-10
            r,=[r for r in scores0 if r['rate']=='0.01' and r['arm']==a and r['evaluation']==scope and r['round']==str(i)]
            assert abs(float(r['source_nll'])-nll)<1e-8
            assert abs(nll-floor-avg(outside)-avg(within))<1e-10
            rows.append([scope,a,i,*[f'{v:.9f}'for v in [floor,avg(outside),avg(within),nll,
                     ll[n==1].mean(),np.average(ll[n>1],weights=n[n>1]),avg(good),avg(p.max(1))]]])
            for key in focus:
                j=pairs.index(key)
                valid=''.join(str(v+1)for v in np.where(y[j])[0])
                examples.append([scope,a,i,*key,valid,*[f'{v:.12f}'for v in p[j]]])
    csvout(out/'decomposition.csv',rows)
    csvout(out/'examples.csv',examples)
    print('NLL identity and comparison to preregistered score table passed.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('matrix',type=Path);p.add_argument('out',type=Path)
    compute(**vars(p.parse_args()))
