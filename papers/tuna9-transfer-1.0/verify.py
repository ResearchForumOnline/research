"""Independent audit using Python's standard library. No credentials or network."""
import hashlib,json,csv,sys
from collections import Counter, defaultdict
from pathlib import Path
from math import isclose, sqrt
from statistics import mean,stdev
R=Path(__file__).resolve().parent
def obj(rel):
    return json.loads((R/rel).read_text(encoding='utf-8'))
def table(label):
    with (R/'tables'/(label+'.csv')).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def close(a,b):
    if not isclose(float(a),float(b),abs_tol=1e-10):raise ValueError((a,b))
def verify():
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    checks=R/'SHA256SUMS'
    if checks.exists():
        items=checks.read_text().splitlines()
        for item in items:
            value,name=item.split('  ',1)
            assert hashlib.sha256((R/name).read_bytes()).hexdigest()==value,name
        print(len(items),'published file hashes verified')
    labels=obj('manifest.json')
    pilot=obj('primary-manifest.json')
    assert len(pilot)==8 and all(labels[k]==v for k,v in pilot.items())
    evidence={row['label']:row for row in obj('data/provenance.json')}
    labels=labels|obj('isolated.json')
    plan=labels|obj('basis.json')|{'order':{'shots':2048,'excite':[0,2,3,7]}}
    assert set(evidence)==set(plan) and len(plan)==85
    assert len({r['job_id'] for r in evidence.values()})==85
    where={(r['job'],r['method']):r for r in table('edges')}
    assert len(where)==200
    basis={(r['block'],int(r['q'])):r for r in table('basis')}
    totals=Counter();scores=defaultdict(dict); diag=defaultdict(list); num=0
    extra=defaultdict(dict)
    for name,detail in plan.items():
        meta=evidence[name]
        assert meta['backend_name']=='Tuna-9' and meta['is_hardware'] and meta['backend_type']==6
        assert meta['state']=='completed' and meta['backend_id'] is not None
        cq=R/'circuits'/(name+'.cq')
        assert hashlib.sha256(cq.read_text().encode('ascii')).hexdigest()==meta['sha256_lf']
        rec=obj('data/'+name+'.result.json')
        sub=obj('data/'+name+'.submit.json')
        assert sub['sha256']==hashlib.sha256(cq.read_bytes()).hexdigest()
        assert rec['result']['job_id']==rec['job']['id']==sub['job_id']==meta['job_id']
        hist=rec['result']['results']
        assert Counter(rec['result']['raw_data'])==hist and all(type(x)==int for x in hist.values())
        n=sum(hist.values());num+=n
        assert n==detail['shots']==meta['shots']==rec['result']['shots_done']
        if name not in labels:
            for q in range(9):
                n1=sum(v for s,v in hist.items() if (int(s,2)>>q)&1)
                assert n1==int(basis[name,q]['ones'])
            continue
        for lane,(a,b) in enumerate(detail['edges']):
            op=detail['arms'][lane]
            s=detail['state'] if isinstance(detail['state'],str) else detail['state'][lane]
            row=where[name,op]
            assert row['edge']==f'{a}-{b}' and int(row['id'])==meta['job_id']
            counts=Counter()
            for w,val in hist.items():
                z=int(w,2)
                k=((z>>a)&1)+2*((z>>b)&1)
                counts[k]+=val
            for k in range(4):assert counts[k]==int(row[f'n{k:02b}'])
            v=counts[1 if s=='z+' else 3]
            close(v/n,row['score'])
            if name in pilot:
                key='fixed' if op.startswith('fixed') else op
                totals[key]+=v
                scores[key][name]=v/n
            if name[0]=='i':extra[op.rstrip('+-')][detail['block']]=v/n
            if name[0] in 'cdeghj':diag[op,s].append(v/n)
    assert num==149504,num
    for row in table('primary'):
        total=totals[row['method']]
        assert total==int(row['n01'])
        close(total/32768,row['score'])
    for row in table('contrasts'):
        k,l=row['contrast'].split(' - ')
        dx=[scores[k][j]-scores[l][j] for j in sorted(pilot)]
        half=2.3646242515927844*stdev(dx)/sqrt(8)
        close(mean(dx),row['mean']);close(mean(dx)-half,row['lo']);close(mean(dx)+half,row['hi'])
    for row in table('probes'):
        for s in ['x+','x-','y+','y-','z+','z-']:close(mean(diag[row['method'],s]),row[s])
    for row in table('isolated'):
        close(mean(extra[row['method']].values()),row['score'])
    for row in table('isolated_differences'):
        k,l=row['contrast'].split(' - ')
        dx=[extra[k][j]-extra[l][j] for j in range(8)]
        half=2.3646242515927844*stdev(dx)/sqrt(8)
        close(mean(dx),row['mean']);close(mean(dx)-half,row['lo']);close(mean(dx)+half,row['hi'])
    print('Verified',num,'processor shots, 200 circuit placements, all primary contrasts and six-state scores.')
    print('Right arrivals per 32768 observations:',dict(totals))
if __name__=='__main__':verify()
