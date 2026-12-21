"""Re-score the 2,000 direct replies. No network, model files or packages required."""
from pathlib import Path
from collections import Counter
from statistics import median
from math import comb
import io, csv, random, json, itertools, argparse
from score import match, test, sha, read

GROUPS = 'RQLGA'
LOCAL = ('U2','U3','U4','U5')
NREP = 10000
SEED = 16432076

def validation():
    test()
    assert __debug__, 'Run without -O'
    for p,expected in read('lock.json').items():
        assert sha(Path(p).read_bytes()) == expected, p
    questions = read('question-index.json')['items']
    assert len(questions)==len({q['id'] for q in questions})==len({q['prompt_sha256'] for q in questions})==200
    assert Counter(q['group'] for q in questions)=={k:40 for k in GROUPS}
    assert all(q['answer'].strip()==q['answer'] and q['answer'] for q in questions)
    return questions, read('models.json')

def replies(folder,tag,meta,questions):
    lines = Path(folder,tag+'.jsonl').read_bytes().splitlines()
    assert len(lines)==len(questions), (tag,len(lines))
    rows = [json.loads(line) for line in lines]
    for q,r in zip(questions,rows):
        assert r['id']==q['id'] and r['arm']==tag and r['model_sha256']==meta[tag]['sha256']
        assert r['prompt_sha256']==q['prompt_sha256']
        assert r['finish']=={'word':'stop','eos':'stop','limit':'length'}[r['end']]
        assert 0<=r['tokens']<=24 and 0<r['input_tokens']<2025
        assert len(bytes.fromhex(r['input_sha256']))==32
        assert isinstance(r['answer'],str) and isinstance(r['trace_withheld'],bool)
        if r['trace_withheld']:assert not r['answer']
        assert r['seconds']>0
    return rows

def evaluate(questions,rows):
    matched = [match(q,r) for q,r in zip(questions,rows)]
    norm,strict = zip(*matched)
    by_group = {k:sum(v for q,v in zip(questions,norm) if q['group']==k) for k in GROUPS}
    exact_by_group = {k:sum(v for q,v in zip(questions,strict) if q['group']==k) for k in GROUPS}
    assert sum(by_group.values())==sum(norm)>=sum(strict)==sum(exact_by_group.values())
    return dict(correct=sum(norm),strict=sum(strict),normalized_extra=sum(norm)-sum(strict),
                topics=by_group,strict_topics=exact_by_group,
                limited=sum(r['finish']=='length' for r in rows),
                withheld=sum(r['trace_withheld'] for r in rows),
                empty=sum(not r['answer'].strip() and not r['trace_withheld'] for r in rows),
                median_seconds=round(median(r['seconds'] for r in rows),3),
                seconds=round(sum(r['seconds'] for r in rows),2),
                tokens=sum(r['tokens'] for r in rows)), norm, strict

def rank(candidates,totals,meta):
    return sorted(candidates,key=lambda k:(-totals[k]['correct'],-totals[k]['strict'],meta[k]['bytes']))

def pair(a,b):
    n=len(a)
    both=sum(x and y for x,y in zip(a,b))
    wins,losses=sum(a)-both,sum(b)-both
    d=wins+losses
    prob=min(1.0,2*sum(comb(d,j) for j in range(min(wins,losses)+1))/(2**d))
    return dict(both=both,wins=wins,losses=losses,neither=n-both-d,
                delta=wins-losses,pp=(wins-losses)*100/n,exact_p=prob)

def compare(norm,strict,rows,questions):
    tags=list(norm)
    focal='U5'
    contrasts={k:pair(norm[focal],norm[k]) for k in tags if k!=focal}
    # Familywise Holm adjustment over the nine comparisons with the new Q5.
    running=0
    for rank_i,k in enumerate(sorted(contrasts,key=lambda key:contrasts[key]['exact_p'])):
        r=contrasts[k]
        p=(len(contrasts)-rank_i)*r['exact_p']
        running=max(running,min(1.,p))
        r['holm_p']=running
        r['same_input_hash']=sum(x['input_sha256']==y['input_sha256'] for x,y in zip(rows[focal],rows[k]))
        r['strict']=pair(strict[focal],strict[k])
    # Use identical resampled item positions across arms, within each topic.
    idx=[[i for i,q in enumerate(questions) if q['group']==g] for g in GROUPS]
    pick=random.Random(SEED).choices
    diffs={k:[] for k in contrasts}
    for _ in range(NREP):
        selection=[i for group in idx for i in pick(group,k=len(group))]
        counts={k:sum(map(a.__getitem__,selection)) for k,a in norm.items()}
        for k in contrasts:diffs[k].append((counts[focal]-counts[k])/2)
    for k,v in diffs.items():
        v.sort()
        contrasts[k]['bootstrap_95pp']=[v[249],v[9749]]
    return contrasts

def report(folder):
    questions,meta=validation()
    # F16 was stopped for resource reasons. Never mix the partial run into rankings.
    meta.pop('ZF')
    rows={k:replies(folder,k,meta,questions) for k in meta}
    totals,norm,strict={},{},{}
    for tag in meta:
        totals[tag],norm[tag],strict[tag]=evaluate(questions,rows[tag])
    full_order=rank(meta,totals,meta)
    local_order=rank(LOCAL,totals,meta)
    leave_out={}
    for g in GROUPS:
        partial={k:dict(correct=v['correct']-v['topics'][g],strict=v['strict']-v['strict_topics'][g]) for k,v in totals.items()}
        order=rank(LOCAL,partial,meta)
        leave_out[g]=dict(local_order=order,counts={k:partial[k]['correct'] for k in LOCAL})
    all_pairs={a+'-'+b:pair(norm[a],norm[b]) for a,b in itertools.combinations(meta,2)}
    summary=dict(exclusion='ZF stopped for resource reasons after 53/200 items. Partial replies excluded from all comparisons.',items=200,arms=len(meta),responses=200*len(meta),totals=totals,order=full_order,local_order=local_order,
                 q5_comparisons=compare(norm,strict,rows,questions),leave_out=leave_out,all_pairs=all_pairs,
                 new_first_second=pair(norm[local_order[0]],norm[local_order[1]]))
    scores=io.StringIO()
    writer=csv.writer(scores,lineterminator='\n')
    writer.writerow(['id','key']+[k+'_'+kind for k in meta for kind in ('primary','strict')])
    for i,q in enumerate(questions):
        writer.writerow([q['id'],q['answer']]+[int(values[k][i]) for k in meta for values in (norm,strict)])
    return summary,scores.getvalue().encode()

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    cli=argparse.ArgumentParser()
    cli.add_argument('--folder',default='runs')
    cli.add_argument('--write',action='store_true',help='write new results in an empty destination only')
    cli.add_argument('--destination',default='.')
    cfg=cli.parse_args()
    target=Path(cfg.destination)
    if not cfg.write and (target/'SHA256SUMS').is_file():
        for line in (target/'SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
            hexd,path=line.split('  ',1)
            f=(target/path).resolve()
            assert f.is_relative_to(target.resolve()) and sha(f.read_bytes())==hexd,path
    result,scores=report(cfg.folder)
    dest=target/'summary.json'
    matrix=target/'scores.csv'
    if cfg.write:
        target.mkdir(exist_ok=True,parents=True)
        with dest.open('xb') as f:f.write((json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode())
        with matrix.open('xb') as f:f.write(scores)
    else:
        assert read(dest)==result and matrix.read_bytes()==scores,'A score or summary changed'
    for k in result['order']:
        d=result['totals'][k]
        print(k,d['correct'],d['strict'],*[d['topics'][g] for g in GROUPS])
    print('Verified',result['responses'],'responses. Selected',result['local_order'][0])

