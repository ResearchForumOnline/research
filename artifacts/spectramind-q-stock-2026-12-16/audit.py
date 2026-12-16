"""Verify case order, complete pairs, and outcomes. Rebuild the result tables offline."""
from pathlib import Path
from statistics import median
from decimal import Decimal
from math import comb
import re,json,sys
from items import items,digest
from run import ARMS,FLAGS,PAYLOAD,MODELS,TEMPLATES,encode
def score(x,y):
    a=x['answer'].strip()
    finished=x['finish']=='stop' and not x['trace_withheld']
    exact=finished and a==y
    b=a.strip(' *' + chr(96)).strip().replace('−','-').removesuffix('.').strip()
    acceptable=b.casefold()==y.casefold()
    if y not in ('-0','+0') and re.fullmatch(r'-?(?:0|[1-9]\d*)(?:\.\d+)?',y) and re.fullmatch(r'[+-]?\d+(?:\.\d+)?',b):
        acceptable=Decimal(y)==Decimal(b)
    return dict(exact=exact,relaxed=finished and acceptable,cut=x['finish']=='length')
def contrast(a,b,metric):
    gain=[k for k in a if b[k][metric] and not a[k][metric]]
    loss=[k for k in a if a[k][metric] and not b[k][metric]]
    n=len(gain)+len(loss)
    tail=min(1,2*sum(comb(n,j)for j in range(min(len(gain),len(loss))+1))/2**n)
    return dict(gain=gain,loss=loss,net=len(gain)-len(loss),paired_two_sided=round(tail,6))
def analyze(cases,root):
    assert __debug__
    spec=dict(flags=FLAGS,request=PAYLOAD,templates=TEMPLATES,weights=MODELS,order=[x['prompt_sha256']for x in cases])
    assert encode(spec)==(root/'settings.json').read_bytes()
    out={};s={}
    for arm in ARMS:
        rows=[json.loads(l)for l in (root/(arm+'.jsonl')).read_bytes().splitlines()]
        s[arm]={}
        for x,item in zip(rows,cases,strict=True):
            assert x['id']==item['id']and x['arm']==arm and x['prompt_sha256']==item['prompt_sha256']
            assert x['finish']in ('length','stop') and 0<=x['tokens']<=PAYLOAD['max_tokens'] and x['seconds']>0
            v=score(x,item['answer'])
            s[arm][item['id']]={**x,**v}
    for g in ('all','R','Q','L','G'):
        rows={arm:{k:v for k,v in vals.items()if g=='all'or k.startswith(g)}for arm,vals in s.items()}
        totals={}
        for arm,rs in rows.items():
            total={key:sum(x[key]for x in rs.values())for key in ('exact','relaxed','tokens','input_tokens','cut','trace_withheld')}
            totals[arm]=dict(**total,n=len(rs),median_seconds=round(median(x['seconds']for x in rs.values()),4))
        pairs={a+'_'+b:{metric:contrast(rows[a],rows[b],metric) for metric in ('exact','relaxed')}for a,b in [('SS','QQ'),('SS','QS'),('SQ','QQ'),('SS','SQ'),('QS','QQ')]}
        out[g]=dict(totals=totals,pairs=pairs)
    return out
if __name__=='__main__':
    cases=items(Path(sys.argv[1]).read_bytes())
    report=analyze(cases,Path(sys.argv[2]))
    if len(sys.argv)>3:assert json.loads(Path(sys.argv[3]).read_bytes())==report
    print(json.dumps(report,ensure_ascii=False,indent=2))
