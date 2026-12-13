"""Standard-library analysis of the three local language model studies. Python 3.12."""
from pathlib import Path
from collections import Counter
from statistics import median
from itertools import combinations
from hashlib import sha256
import csv, json, re, sys
D=Path(__file__).resolve().parent
def table(name,ints=''):
    with (D/(name+'.csv')).open(newline='',encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        for key in ints.split():r[key]=int(r[key])
    return rows
def sums(rows,field):
    return sum(x[field] for x in rows)
def window(A,B,metric):
    def cost(m):return sorted(x[metric] for x in m if x['correct'])
    a,b=cost(A),cost(B)
    gaps=[(t,sum(x<=t for x in a)-sum(x<=t for x in b)) for t in sorted(set(a+b+[0]))]
    return dict(min_gap=min(x[1] for x in gaps),peak=max(x[1] for x in gaps),earliest_peak=max(gaps,key=lambda x:x[1])[0],first_lead=next((t for t,v in gaps if v>0),None),max_deficit_at=min(gaps,key=lambda x:x[1])[0],last_deficit=max((t for t,v in gaps if v<0),default=None))
def q4():
    rows=table('qwen4','correct requests prompt completion milliseconds at_limit position')
    assert len(rows)==len({(x['host'],x['release'],x['task']) for x in rows})==216
    result={}
    for host in ['windows','kaggle']:
        by={}
        for model in ['Runtime','Research v1','Research v2']:
            m=[x for x in rows if x['host']==host and x['release']==model]
            assert len(m)==36 and [r['position'] for r in m]==list(range(1,37))
            by[model]=m
            result[host+' '+model]={}
            for g in ['all','reasoning','tools']:
                a=[x for x in m if g=='all' or x['category']==g]
                s={k:sums(a,k) for k in ['correct','requests','prompt','completion','milliseconds','at_limit']}
                s['median_ms']=median(x['milliseconds'] for x in a)
                s['tokens_per_pass']=s['completion']/s['correct']
                s['ms_per_pass']=s['milliseconds']/s['correct']
                result[host+' '+model][g]=s
        for ref in ['Runtime','Research v1']:
            a,b=by['Research v2'],by[ref]
            assert [(x['task'],x['category']) for x in a]==[(x['task'],x['category']) for x in b]
            pairs=list(zip(a,b))
            same=[(x,y) for x,y in pairs if x['correct'] and y['correct']]
            fmt={}
            for k in ['completion','milliseconds']:
                delta=[y[k]-x[k] for x,y in pairs]
                fmt[k]=dict(total_saved=sum(delta),reduction=sum(delta)/sums(b,k),
                   reasoning_saved=sum(y[k]-x[k] for x,y in pairs if x['category']=='reasoning'),
                   drop_one_range=[sum(delta)-max(delta),sum(delta)-min(delta)],
                   no_limit_saved=sum(y[k]-x[k] for x,y in pairs if not (x['at_limit'] or y['at_limit'])),
                   no_limit_pairs=sum(not(x['at_limit'] or y['at_limit']) for x,y in pairs),
                   faster=sum(x[k]<y[k] for x,y in pairs),tied=sum(x[k]==y[k] for x,y in pairs),
                   common_n=len(same),common_totals=[sum(p[i][k] for p in same) for i in (0,1)],
                   common_lower=sum(x[k]<y[k] for x,y in same),common_tied=sum(x[k]==y[k] for x,y in same),
                   deadline=window(a,b,k))
            result[host+' v2 vs '+ref]=fmt
    return result
def spectra():
    rows=table('spectra','correct microseconds')
    d=[x for x in rows if x['panel']=='OpenZero-08']
    f=[x for x in rows if x['panel']=='ZeroThink-09']
    assert len(d)==len({(x['model'],x['task']) for x in d})==130
    assert len(f)==len({x['task'] for x in f})==10 and not {x['task'] for x in d}&{x['task'] for x in f}
    assert Counter(x['source'] for x in d)=={'first':20,'both':60,'extended':50}
    m={k:[x for x in d if x['model']==k] for k in sorted({x['model'] for x in d})}
    assert len(m)==13 and all(len(x)==10 for x in m.values()) and len({x['task'] for x in d})==10
    def counts(a):
        return [sums(a,'correct'),sums(a,'microseconds')/1000000,median(x['microseconds'] for x in a)/1000000]+[sum(x['correct'] for x in a if x['microseconds']<=sec*1000000) for sec in [5,10,15,20,25]]
    score={k:counts(a) for k,a in m.items()}
    def dominates(a,b):
        return a[0]>=b[0] and a[1]<=b[1] and (a[0]>b[0] or a[1]<b[1])
    frontier=[k for k in score if not any(dominates(v,score[k]) for v in score.values())]
    cover={k:{x['task'] for x in v if x['correct']} for k,v in m.items()}
    optimal=[(a,b,score[a][1]+score[b][1]) for a,b in combinations(m,2) if len(cover[a]|cover[b])==10]
    best=sorted(optimal,key=lambda x:x[2])
    spec='spectra8-q8:latest'
    z='talktoaizero-q6:latest'
    s=[x for x in f if x['status']=='success']
    assert len(f)==sum(x['status']=='error' for x in f)+len(s)
    assert sums(s,'correct')==sums(f,'correct')
    threshold=sorted({0}|{x['microseconds'] for x in d if x['correct']})
    leaders={}
    for t in threshold:
        passes={k:sum(x['correct'] for x in v if x['microseconds']<=t) for k,v in m.items()}
        if max(passes.values()) not in leaders:
            leaders[max(passes.values())]=[t/1000000,sorted(k for k,v in passes.items() if v==max(passes.values()))]
    return dict(score=score,frontier=frontier,full_pairs=len(best),best=best[:3],spectra_partners=[k for k in m if len(cover[k]|cover[spec])==10],
       shared=sorted(cover[z]&cover[spec]),spectra_only=sorted(cover[spec]-cover[z]),zero_only=sorted(cover[z]-cover[spec]),
       earliest=leaders,followup=dict(total=counts(f),answered=counts(s),errors=len(f)-len(s),error_us=sums(f,'microseconds')-sums(s,'microseconds')))
def small():
    suite=table('probe')
    assert sha256((D/'probe.csv').read_bytes()).hexdigest()=='afebe769a6bff9cec201e738ab9fc90e0b0aa40a0ebe06d5e9e1fd8a3512641c'
    out={}
    letters={}
    for name in ('responses','limited'):
        a=table(name)
        assert len(a)==len(suite)==96 and all(all(p[k]==q[k] for k in ('item','family','state','order','expected')) for p,q in zip(a,suite))
        def lead(r):
            mat=re.match(r'([AB])\b',r['output'].strip())
            return mat[1] if mat else '?'
        letters[name]=[lead(r) for r in a]
        for mode in ['exact','leading']:
            result={}
            for g in ['all','status','identity','threshold','conjunction']:
                s=[r for r in a if g=='all' or r['family']==g]
                def answer(r):return r['output'].strip() if mode=='exact' else lead(r)
                def ok(r):return answer(r)==r['expected']
                def complete(keys):
                    buckets={}
                    for r in s:buckets.setdefault(tuple(r[k] for k in keys),[]).append(ok(r))
                    return sum(all(values) for values in buckets.values())
                result[g]=dict(passed=sum(map(ok,s)),valid=sum(answer(r) in ('A','B') for r in s),
                    A=sum(answer(r)=='A' for r in s),B=sum(answer(r)=='B' for r in s),
                    same_state_both_orders=complete(['item','state']),same_order_both_states=complete(['item','order']),
                    four=complete(['item']),at_cap=sum(int(r['limit']) for r in s),
                    cells=[sum(ok(r) for r in s if r['state']==x and r['order']==y) for x in '01' for y in '01'])
            out[name+' '+mode]=result
    out['changed_leading']=sum(a!=b for a,b in zip(*letters.values()))
    return out
if __name__=='__main__':
    report={'qwen4':q4(),'spectra':spectra()}
    if '--historical-only' not in sys.argv:report['openzero']=small()
    print(json.dumps(report,indent=2,sort_keys=True))
