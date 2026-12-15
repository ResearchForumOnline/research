"""Recalculate the paper's descriptive estimates without a network, model or external dependencies."""
from pathlib import Path
import hashlib, json, math, re, os, statistics as stats, sys
from fractions import Fraction
from grade import grade
from equivalent import equivalent
assert __debug__, 'Run Python without -O'
here=Path(__file__).resolve().parent
os.chdir(here)
def load(n):return json.loads(Path(n+'.json').read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def wins(a,b):
    assert set(a)==set(b)
    pos=[k for k in a if b[k] and not a[k]]
    neg=[k for k in a if a[k] and not b[k]]
    n=len(pos)+len(neg)
    return dict(gain=pos,loss=neg,net=len(pos)-len(neg),both=sum(a[k] and b[k]for k in b),neither=sum(not a[k] and not b[k]for k in b),
        sign_tail=min(1,2*sum(math.comb(n,k) for k in range(1+min(len(pos),len(neg))))/2**n))
def keyed(rows,field='passed'):return {r['id']:r[field]for r in rows}
if Path('SHA256SUMS').exists():
    for line in Path('SHA256SUMS').read_text().splitlines():
        digest,file=line.split('  ',1)
        assert sha(file)==digest,file
assert sha('validation.json')=='a7366d890ed2f57130f68097813865b0b417c11238e333e52cbde57525eb0586'
v=load('validation');data=load('responses')
report={};held=[];runs={};reviewed={}
for suite,size in [('comparison',41),('release-suite',39),('quoted',24)]:
    spec=load(suite)
    if suite!='quoted':assert sha(suite+'.json')==v['suites'][suite]
    qm={q['id']:q for q in spec['cases']}
    by={};runs[suite]={};reviewed[suite]={}
    for m,raw in data[suite].items():
        assert [r['id']for r in raw]==list(qm)
        rr=[];sensitivity={}
        for r in raw:
            q=qm[r['id']]
            if r['content'] is None:
                assert m=='Qwen4' and r['id'] in ('qu27','F21') and r['passed']==False
                held.append(r['id']);adj=False
            else:
                assert r['passed']==grade(q,r),(m,r['id'])
                adj=equivalent(q,r) if suite!='quoted' else r['passed']
            if r['id']=='re21':
                assert r['passed'] is None
                continue
            assert type(r['passed']) is bool and type(adj) is bool
            rr.append(r);sensitivity[r['id']]=adj
        assert len(rr)==size
        correct=sum(r['passed'] for r in rr);hits=[r for r in rr if r['finish']=='length']
        provisional=sum(r['passed'] for r in hits)
        tokens=[r['tokens']for r in rr]
        by[m]=dict(n=size,correct=correct,secondary=sum(sensitivity.values()),capped=len(hits),accepted_capped=provisional,complete_correct=correct-provisional,token_total=sum(tokens),token_median=stats.median(tokens),seconds=round(stats.median(r['seconds'] for r in rr),3))
        if suite!='quoted':
            z=v['results'][suite][m]
            assert (correct,sum(sensitivity.values()),sum(tokens),len(hits))==(z['strict'],z['secondary'],z['output_tokens'],z['capped'])
        else:
            for group in ['control','quoted']:
                g=[r for r in rr if r['group']==group]
                by[m][group]=sum(r['passed']for r in g)
                assert len(g)==12 and v['additional'][m]['quoted/'+group]['passed']==by[m][group]
        runs[suite][m]=keyed(rr);reviewed[suite][m]=sensitivity
    pairs=[('Qwen4','Context'),('Context','Final'),('Qwen4','Final')]
    report[suite]=dict(summary=by,pairs={a+'->'+b:wins(runs[suite][a],runs[suite][b])for a,b in pairs},secondary_pairs={a+'->'+b:wins(reviewed[suite][a],reviewed[suite][b])for a,b in pairs})
assert held==['qu27','F21']
fresh=report['release-suite']['summary'];fo=fresh['Final'];ref=fresh['Context']
# Score S(w) gives weight w to a pass with a length stop.
w=Fraction(fo['complete_correct']-ref['complete_correct'],ref['accepted_capped']-fo['accepted_capped'])
assert w==Fraction(9,13)
report['tie_weight']=str(w)
notebook=load('notebook-new')
assert sha('notebook-new.json')==v['notebook_mode_protocol']
nm={q['id']:q for q in notebook['cases']};modes={}
for mode in ['direct','high']:
    rows=[x for x in data['notebook'] if x['mode']==mode]
    assert len(rows)==16 and {r['id'] for r in rows}==set(nm)
    for x in rows:
        assert bool(re.fullmatch(nm[x['id']]['accept'],x['answer'],re.I))==x['passed']
    modes[mode]=dict(passes=sum(x['passed']for x in rows),capped=sum(x['capped']for x in rows),median=round(stats.median(x['seconds']for x in rows),2))
    assert modes[mode]['passes']==v['notebook_modes'][mode]['passed']
modes['paired']=wins(*(keyed([r for r in data['notebook'] if r['mode']==m]) for m in ('direct','high')))
report['notebook']=modes
if Path('repeat.json').exists():
    rpt=load('repeat');sel=[r for r in data['release-suite']['Context']if r['finish']=='length']
    original={r['id']:r for r in sel};assert len(original)==15
    expected=[[r['id'],n]for i,r in enumerate(sel) for n in ((42,126) if i%2==0 else (126,42))]
    assert rpt['order']==expected==[[r['id'],r['budget']]for r in rpt['rows']]
    qm={q['id']:q for q in load('release-suite')['cases']}
    repeat={};experiments={}
    for n in (42,126):
        rows=[r for r in rpt['rows']if r['budget']==n]
        experiments[n]={r['id']:r for r in rows}
        for r in rows:
            assert r['content'] is not None and r['passed']==grade(qm[r['id']],r)
            assert r['finish'] in ['length','stop']and r['tokens']<=n
        repeat[str(n)]=dict(passes=sum(r['passed'] for r in rows),completed=sum(r['finish']=='stop' for r in rows),
            complete_correct=sum(r['finish']=='stop' and r['passed']for r in rows),
            secondary=sum(equivalent(qm[r['id']],r)for r in rows),
            median_tokens=stats.median(r['tokens']for r in rows),total_tokens=sum(r['tokens']for r in rows),
            median_s=round(stats.median(r['seconds']for r in rows),3))
    repeat['identical_original']=sum(original[k]['content']==t['content'] for k,t in experiments[42].items())
    repeat['shared_prefix']=sum(experiments[126][k]['content'].startswith(t['content'])for k,t in experiments[42].items())
    repeat['paired']=wins(*(keyed(experiments[n].values()) for n in (42,126)))
    # Exploratory check for the two new numerical matches. Preserve the scorer's original decisions.
    assert repeat['paired']['gain']==['F21','F23'] and not repeat['paired']['loss']
    first={}
    for k,goal in [('F21',72+2*8),('F23',3*4)]:
        first[k]={}
        for n in (42,126):
            r=experiments[n][k]
            value=int(re.search(r'\b[0-9]+\b',r['content'])[0])
            first[k][str(n)]=dict(value=value,expected=goal,correct=value==goal)
            assert not first[k][str(n)]['correct'] and (r['finish']=='length')
    repeat['leading_numbers']=first
    report['repeat']=repeat
if Path('tables.json').exists():assert report==load('tables'),'Published tables do not match'
print(json.dumps(report,ensure_ascii=False,indent=2))
