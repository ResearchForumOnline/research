"""Recalculate the published contrasts using only the tables in the preprint.
No model outputs, prompt sets, tuning data, tokens or network access required.
Copyright 2026 Shafaet Brady Hussain. MIT licence. See LICENSE-MIT.txt.
"""
from itertools import product
import json
assert __debug__, 'Please keep assertions enabled'
# A = v2. B = v2 + Q template. C = Q weights + v2 template. D = Q.
SIZES = [48,39,24,24,41]
SETS = ['New questions','Transfer retest','Extraction','GSM8K sample','Initial retest']
# Column order matches SETS. Each row is one bin in the four-bit histogram.
HISTOGRAM = {
    '0000': [16, 3, 0, 12, 1],
    '0001': [0, 1, 0, 2, 0],
    '0010': [1, 0, 0, 0, 0],
    '0011': [2, 0, 0, 1, 0],
    '0100': [0, 0, 0, 1, 0],
    '0101': [5, 2, 0, 0, 0],
    '0110': [1, 1, 0, 0, 0],
    '0111': [0, 2, 0, 0, 0],
    '1000': [0, 0, 0, 1, 0],
    '1001': [0, 0, 0, 0, 0],
    '1010': [1, 1, 0, 0, 0],
    '1011': [0, 0, 0, 0, 2],
    '1100': [0, 0, 0, 0, 0],
    '1101': [1, 0, 0, 0, 2],
    '1110': [0, 1, 0, 0, 0],
    '1111': [21, 28, 24, 7, 36],
}
# Independently transcribed marginal counts, checked against all 16 patterns below.
MARGINALS = [[23, 28, 26, 29], [30, 34, 33, 33], [24, 24, 24, 24], [8, 8, 8, 10], [40, 38, 38, 40]]
# Each row gives v2 passes, v2-to-Q gains, v2-to-Q losses and Q passes out of 16.
NOTEBOOK = {'direct': [9, 5, 2, 12], 'high': [14, 2, 0, 16]}

def summarize(column):
    bins={k:v[column] for k,v in HISTOGRAM.items()}
    assert set(bins)=={''.join(p)for p in product('01',repeat=4)}
    assert all(type(n)is int and n>=0 for n in bins.values())
    assert sum(bins.values())==SIZES[column]
    a,b,c,d=[sum(n for k,n in bins.items()if k[j]=='1')for j in range(4)]
    assert [a,b,c,d]==MARGINALS[column]
    gains=sum(n for k,n in bins.items()if k[0]+k[3]=='01')
    losses=sum(n for k,n in bins.items()if k[0]+k[3]=='10')
    assert gains-losses==d-a
    interaction=d-b-c+a
    item_interactions={i:0 for i in range(-2,3)}
    for k,n in bins.items():
        i,j,m,p=map(int,k)
        item_interactions[p-j-m+i]+=n
    assert sum(i*n for i,n in item_interactions.items())==interaction
    assert (b-a)+(c-a)+interaction==d-a
    return dict(n=sum(bins.values()),passed=[a,b,c,d],template_at_v2=b-a,
        template_at_Q=d-c,update_at_v2_template=c-a,update_at_Q_template=d-b,
        interaction=interaction,net=d-a,gains=gains,losses=losses,
        only_full=bins['0001'],template_route=bins['0101'],weight_route=bins['0011'],
        both_routes=bins['0111'],fixed_separately_failed_together=bins['0110'],
        only_v2=bins['1000'],both_fail_separately_pass_together=bins['1001'],
        unchanging=bins['0000']+bins['1111'],item_interactions=item_interactions)

def audit():
    results={s:summarize(i) for i,s in enumerate(SETS)}
    assert sum(x['n']for x in results.values())==176
    for mode,(start,up,down,end)in NOTEBOOK.items():
        assert 0<=down<=start<=16 and 0<=up<=16-start and start+up-down==end
    return dict(question_sets=results,notebook=NOTEBOOK,
        scope='The arithmetic check does not rerun inference or verify the original grades.')

if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
