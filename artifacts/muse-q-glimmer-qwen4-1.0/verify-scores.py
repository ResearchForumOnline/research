"""From the release folder, run python verify-scores.py with Python 3.11+.
The input consists of the 64 public questions and five sets of recorded replies.
This checks the published arithmetic, not the model provenance or the reference key.
"""
import math, json, re, hashlib
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
root=Path(__file__).resolve().parent
def data():
    html=(root/'comparison.html').read_text('utf8')
    rows,_=json.JSONDecoder().raw_decode(html.split('const data=',1)[1])
    assert len(rows)==len({x['id'] for x in rows})==64
    return rows
def score(x,y):
    answer=x['answer'].strip()
    stopped=x['finish']=='stop' and not x['trace_withheld']
    basic=answer.strip(' *'+chr(96)).strip().replace('−','-').removesuffix('.').strip()
    relaxed=basic.casefold()==y.casefold()
    if y not in ('-0','+0') and re.fullmatch(r'-?(?:0|[1-9]\d*)(?:\.\d+)?',y) and re.fullmatch(r'[+-]?\d+(?:\.\d+)?',basic):
        relaxed=Decimal(y)==Decimal(basic)
    def number(s):
        if len(s)>80 or not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]+)?|[0-9]+/[0-9]+)',s):return None
        try:return Fraction(s)
        except (ValueError,ZeroDivisionError):return None
    def clean(s):return s.strip().strip(' *'+chr(96)).strip().replace('−','-').removesuffix('.').strip().casefold()
    yy=clean(y)
    expected=number(yy) if not re.fullmatch(r'[+-]0|0[0-9]+',yy) else None
    lines=[z.strip() for z in answer.splitlines() if z.strip()]
    value=relaxed
    if not relaxed and lines:
        if expected is None:value=yy in (clean(lines[0]),clean(lines[-1]))
        else:value=number(clean(lines[-1].rsplit('=',1)[-1]))==expected
    return dict(exact=stopped and answer==y,relaxed=stopped and relaxed,value=stopped and value,cut=x['finish']=='length')
def contrast(A,B,key):
    wins=[y['id'] for x,y in zip(A,B,strict=True) if y[key] and not x[key]]
    losses=[x['id'] for x,y in zip(A,B,strict=True) if x[key] and not y[key]]
    n=len(wins)+len(losses)
    tail=min(1,2*sum(math.comb(n,j) for j in range(1+min(len(wins),len(losses))))/2**n)
    return dict(wins=wins,losses=losses,net=len(wins)-len(losses),pp=100*(len(wins)-len(losses))/len(A),p_two_sided=tail)

def main():
    reference=json.loads((root/'scores.json').read_text('utf8'))
    questions=data()
    rows={}
    for arm in ['SS','QQ','Q4','Q5','Q3']:
        allrows=[]
        for q in questions:
            part=q['arms'][arm]
            x=dict(answer=part['answer'],finish=part['finish'],trace_withheld=False)
            v=score(x,q['reference'])
            assert all(part[k]==v[k] for k in ('exact','relaxed','value'))
            allrows.append(dict(id=q['id'],**v))
        totals={k:sum(x[k] for x in allrows) for k in ('exact','relaxed','value','cut')}
        assert all(reference['totals'][arm][k]==v for k,v in totals.items())
        assert all(reference['totals'][arm]['groups'][g]==sum(x['exact'] for x,q in zip(allrows,questions) if q['group']==g) for g in 'RQLG')
        print(arm,totals)
        for old,prior in rows.items():
            for m in ('exact','relaxed','value'):
                assert contrast(prior,allrows,m)==reference['comparisons'][old+'-to-'+arm][m]
        rows[arm]=allrows
    print('Verified the 64 paired records and all ten main contrasts.')
    control=json.loads((root/'q4-control.json').read_text('utf8'))
    arms=control['answers']
    primary=json.loads((root/'glimmer-answers.json').read_text('utf8'))
    assert set(primary)=={'Q3','Q4','Q5'}
    for tag,group in primary.items():
        for r,q in zip(group,questions,strict=True):
            assert r['id']==q['id'] and r['arm']==tag
            assert r['prompt_sha256']==hashlib.sha256(q['prompt'].encode()).hexdigest()
            assert all(r[k]==v for k,v in q['arms'][tag].items())
            assert r['input_sha256']==arms['T1'][questions.index(q)]['input_sha256']
    changed=[q['id'] for i,q in enumerate(questions) if arms['B0'][i]['input_sha256']!=arms['T1'][i]['input_sha256']]
    assert changed==control['changed_inputs']
    for arm,items in arms.items():
        for i,(r,q) in enumerate(zip(items,questions,strict=True)):
            assert r['id']==q['id'] and r['prompt_sha256']==hashlib.sha256(q['prompt'].encode()).hexdigest()
            assert r['input_sha256']==arms['T1' if arm[1]=='1' else 'B0'][i]['input_sha256']
            if arm=='T1':
                for k in ['answer','trace_withheld','finish','tokens']:assert r[k]==primary['Q4'][i][k]
            if arm in ('B1','T0') and r['id'] not in changed:
                source='B0' if arm=='B1' else 'T1'
                assert r['reused_from']==source
                assert all(r[k]==arms[source][i][k] for k in ('answer','tokens','finish','input_sha256'))
            else:assert r['reused_from'] is None
            assert all(r[k]==v for k,v in score(r,q['reference']).items())
        vals={k:sum(r[k] for r in items) for k in ('exact','relaxed','value','cut')}
        vals.update(notes_subset=sum(r['exact'] for r in items if r['id'] in changed),fresh=sum(r['reused_from'] is None for r in items))
        assert vals==control['totals'][arm]
    for pair,comp in control['comparisons'].items():
        a,z=pair.split('-to-')
        for metric in ('exact','relaxed','value'):assert contrast(arms[a],arms[z],metric)==comp[metric]
    s=control['totals']
    assert control['interaction']==s['T1']['exact']-s['T0']['exact']-s['B1']['exact']+s['B0']['exact']
    print('Verified all four Q4 control conditions, input matches and paired contrasts.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O to keep checks active.')
    main()
