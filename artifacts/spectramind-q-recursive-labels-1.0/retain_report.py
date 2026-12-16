"""Score each saved whole-grid checkpoint on original private answers. Outputs aggregates only."""
from train import *
def run(cache,weights,out,dev_only):
    rows=[['source','records','arm','round','tokens','top1','target_1to8','top1_1to8','mean_nll']]
    counts={'dev':28}if dev_only else {'train':370,'dev':28}
    for split,n in counts.items():
        records=[]
        for i in range(n):
            with np.load(cache/f'{split}-{i:03d}.npz')as d:
                records.append({k:d[k]for k in ['h','digit','target','actual','top','mx','lse']})
        data={k:np.concatenate([r[k] for r in records])for k in records[0]}
        assert np.max(data['mx']-data['lse'])<=1e-7
        x=data['target']-16
        mask=(x>=0)&(x<8)
        assert np.array_equal(data['actual'][mask],data['digit'][np.flatnonzero(mask),x[mask]])
        for a,i in markers():
            w=np.load(weights/f'{a}{i}.npy')
            vals=full(data,w)
            # Cross-check by blocks, eliminating the fixed non-digit logits by a probability ratio.
            total=logloss=hits=0
            for r in records:
                g=r['target']
                adjusted=r['digit']+r['h']@w
                scores=np.column_stack([r['mx'],adjusted])
                winner=scores.argmax(1)
                pred=np.where(winner==0,r['top'],winner+15)
                hits+=int((g==pred).sum())
                update=(g>=16)&(g<=23)
                truth=r['actual'].astype(float)
                truth[update]=adjusted[update,g[update]-16]
                logloss+=(r['lse']+np.log1p(np.exp(adjusted-r['lse'][:,None]).sum(1))-truth).sum()
                total+=len(g)
            assert hits==vals[1] and total==vals[0] and abs(logloss/total-float(vals[-1]))<1e-8
            rows.append([split,n,a,i,*vals])
            if i in [-1,0,6]:print(split,a,i,vals,flush=True)
    csvout(out,rows)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['cache','weights','out']:p.add_argument(k,type=Path)
    p.add_argument('--dev-only',action='store_true')
    run(**vars(p.parse_args()))
