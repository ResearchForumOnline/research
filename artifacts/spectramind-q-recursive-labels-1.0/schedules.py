"""Exploratory timing study, defined after seeing primary and mixture results.
Use all 20 balanced six-round binary schedules. Hold the folds, training steps,
initial model and sum of original-label weights fixed. Report every round.
"""
from train import *
import sys
def run(matrix,out):
    pairs,fold,y=source()
    with np.load(matrix,allow_pickle=False) as f:
        assert [list(x)for x in pairs]==f['pairs'].tolist()
        h=f['h'].astype('d'); z=f['z'].astype('d')
    arms=[''.join(s) for s in itertools.product('OR',repeat=6) if s.count('O')==3]
    assert len(arms)==20
    measured={(seq,i):np.full_like(z,np.nan)for seq in arms for i in range(1,7)}
    for f in range(5):
        sel=fold!=f
        n=y[sel].sum(axis=1,keepdims=True)
        scale=np.sqrt((n*np.square(h[sel])).sum()/n.sum())
        x=h/scale
        base=fit(x[sel],z[sel],y[sel],np.zeros((2048,8)),.01,40)
        bank={'':base}
        for seq in arms:
            for i,letter in enumerate(seq,start=1):
                before=bank[seq[:i-1]]
                if seq[:i] not in bank:
                    choice=np.argmax(z[sel]+x[sel]@before,axis=1)
                    target=y[sel] if letter=='O' else np.eye(8)[choice]*n
                    bank[seq[:i]]=fit(x[sel],z[sel],target,before,.01,20)
                measured[seq,i][~sel]=z[~sel]+x[~sel]@bank[seq[:i]]
    rows=[['schedule','round','action','original_rounds_to_date','matches','singleton_matches','ambiguous_matches','source_nll']]
    ref=list(csv.DictReader((out/'curves.csv').read_text().splitlines()))
    for (seq,i),v in measured.items():
        assert np.isfinite(v).all()
        result=scores(v,y)[2:]
        prefix=seq[:i]
        if len(set(prefix))==1:
            arm='original'if seq[0]=='O'else'replace'
            row,=[r for r in ref if r['evaluation']=='heldout'and r['rate']=='0.01'and int(r['round'])==i and r['arm']==arm]
            assert int(row['matches'])==result[0] and abs(float(row['source_nll'])-float(result[-1]))<2e-7
        rows.append([seq,i,seq[i-1],prefix.count('O'),*result])
    csvout(out/'schedules.csv',rows)
    print('Verified 20 balanced schedules and their single-policy prefixes.')
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
