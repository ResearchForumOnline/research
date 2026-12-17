"""Offline raw-shot analysis. Refuses missing, failed, unmatched or simulated data."""
import hashlib,json,csv,statistics,collections
from pathlib import Path
import numpy as np
from scipy.stats import t
ROOT=Path(__file__).resolve().parent
D=ROOT/'data'
P=json.loads((ROOT/'manifest.json').read_text())
CAL=json.loads((ROOT/'basis.json').read_text())
ISO=json.loads((ROOT/'isolated.json').read_text())
out=ROOT/'tables'
out.mkdir(exist_ok=True)
def at(s):return json.loads(s.read_text())
def save(name,rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
def raw(label):
    sub=at(D/(label+'.submit.json'))
    rec=at(D/(label+'.result.json'))
    j=rec['job'];res=rec['result']
    assert sub['label']==label and sub['is_hardware'] and sub['backend']=='Tuna-9' and sub['backend_type_id']==6
    assert sub['sha256']==hashlib.sha256((ROOT/'circuits'/(label+'.cq')).read_bytes()).hexdigest()
    assert sub['job_id']==res['job_id']==j['id'] and j['status']=='completed' and j['raw_data_enabled']
    if label!='order':
        assert sub['sha256']==(P|CAL|ISO)[label]['sha256'] and sub['requested']==(P|CAL|ISO)[label]['shots']
    words=res['raw_data']
    assert len(words)==res['shots_done']==res['shots_requested']==j['number_of_shots']==sub['requested']
    assert all(len(w)==9 and not set(w)-{'0','1'} for w in words)
    assert collections.Counter(words)==res['results']
    return words
def orient():
    words=raw('order')
    z='010001101'
    mode,n=collections.Counter(words).most_common(1)[0]
    dist=lambda word,target:sum(i!=j for i,j in zip(word,target))
    deltas=[dist(w,z[::-1])-dist(w,z) for w in words]
    assert abs(sum(deltas)/len(words))>1 and sum(int(d!=0) for d in deltas)>len(words)/2
    if mode in (z,z[::-1]): assert (mode==z)==(sum(deltas)>0)
    return sum(deltas)>0,mode,n
def counts(words,a,b,reverse):
    # In the conventional MSB-first representation the first string char is q8.
    x,y=(8-a,8-b) if reverse else (a,b)
    a1=np.fromiter((int(w[x])+2*int(w[y]) for w in words),dtype=np.int8)
    return a1,np.bincount(a1,minlength=4).tolist()

def collect(labels):
    reverse,mode,n=orient()
    print('Readout order high bit first:',reverse,mode,n)
    rows=[];idx=[];paired={};shot_tot=0
    for label in labels:
        words=raw(label)
        shot_tot+=len(words)
        meta=at(D/(label+'.result.json'))
        j=meta['job'];z=meta['result']
        idx.append(dict(label=label,job_id=j['id'],submitted=j['created_on'],queued=j['queued_at'],finished=j['finished_at'],
                        seconds=z['execution_time_in_seconds'],shots=z['shots_done']))
        if label=='order' or label in CAL:continue
        r=(P|ISO)[label]
        paired[label]={}
        for lane,(arm,(a,b)) in enumerate(zip(r['arms'],r['edges'])):
            state=r['state'][lane] if isinstance(r['state'],list) else r['state']
            obs,c=counts(words,a,b,reverse)
            success=1 if state=='z+' else 3
            key=arm.rstrip('+-') if label.startswith('i') else ('fixed' if arm.startswith('fixed') else arm)
            paired[label][key]=(obs==success).astype(float)
            rows.append(dict(job=label,id=j['id'],round=label[0],method=arm,key=key,edge=f'{a}-{b}',state=state,n00=c[0],n01=c[1],n10=c[2],n11=c[3],shots=len(words),score=c[success]/len(words)))
    assert len({r['job_id'] for r in idx})==len(idx)
    print('Jobs, shots incl pilot, two-bit observations excl calibration:',len(idx),shot_tot,sum(r['shots'] for r in rows))
    return idx,rows,paired

def contrast(paired,names,a,b):
    ds=[paired[k][a]-paired[k][b] for k in names]
    means=np.array([float(x.mean()) for x in ds])
    se=np.sqrt(sum(x.var(ddof=1)/len(x) for x in ds))/len(ds)
    point=means.mean()
    half=t.ppf(.975,len(ds)-1)*means.std(ddof=1)/np.sqrt(len(ds))
    loo=(sum(means)-means)/(len(means)-1)
    return dict(contrast=a+' - '+b,mean=point,lo=point-half,hi=point+half,round_A=means[:4].mean(),round_B=means[4:].mean(),
                loo_min=loo.min(),loo_max=loo.max(),conditional_se=se,jobs_positive=int((means>0).sum()))
def aggregate(rs,column):
    data=[]
    for key in sorted(set(r[column] for r in rs)):
        sel=[r for r in rs if r[column]==key]
        cnt=[sum(r['n'+w] for r in sel) for w in ('00','01','10','11')]
        data.append(dict(method=key,n00=cnt[0],n01=cnt[1],n10=cnt[2],n11=cnt[3],shots=sum(cnt),score=np.mean([r['score'] for r in sel])))
    return data
def analyze(extended=True):
    labels=[c+str(i) for c in 'ab' for i in range(4)]
    idx,rows,paired=collect(['order']+(list(P)+list(CAL)+list(ISO) if extended else labels))
    save('jobs',idx)
    save('edges',rows)
    primary=[r for r in rows if r['job'] in labels]
    per=aggregate(primary,'key')
    save('primary',per);print('Primary',[(r['method'],r['score']) for r in per])
    comp=[contrast(paired,labels,a,b) for a,b in [('pair','fixed'),('pair','direct'),('wall','fixed'),('pair','wall'),('wall','direct')]]
    save('contrasts',comp)
    for row in comp:print(row['contrast'],*(round(float(row[v])*100,3) for v in ('mean','lo','hi','round_A','round_B')))
    passed=all(r['lo']>0 and r['round_A']>0 and r['round_B']>0 for r in comp[:2])
    print('Beat both primary controls under the stated rule?',passed)
    for edge in sorted(set(r['edge'] for r in primary)):
        sub=[r for r in primary if r['edge']==edge]
        assert len(sub)==4 and len({r['key'] for r in sub})==4
    sensitivity=[]
    for name in ['all','pilot','0-1','2-5','3-6','7-8']:
        def keep(edge):
            key='-'.join(sorted(edge.split('-')))
            return name=='all' or (key in ('0-1','2-5') if name=='pilot' else key!=name)
        rr=aggregate([r for r in primary if keep(r['edge'])],'key')
        score={r['method']:r['score'] for r in rr}
        sensitivity.append(dict(selection=name,**score,pair_minus_direct=score['pair']-score['direct'],pair_minus_fixed=score['pair']-score['fixed']))
    save('sensitivity',sensitivity)
    if extended:
        iso=[r for r in rows if r['round']=='i']
        assert len(iso)==40
        summary=aggregate(iso,'key')
        print('Isolated results',[(r['method'],r['score']) for r in summary])
        save('isolated',summary)
        blocks=[]
        for i in range(8):
            sub=[r for r in iso if r['job'][:2]=='i'+str(i)]
            assert len(sub)==5 and len(set(r['edge'] for r in sub))==1 and len(set(r['key'] for r in sub))==5
            blocks.append(dict(block=i,edge=sub[0]['edge'],sign=ISO[sub[0]['job']]['sign'],**{k:next(r['score'] for r in sub if r['key']==k) for k in ('fixed','peak','wall','pair','direct')}))
        save('blocks',blocks)
        comps=[]
        for a,b in [('pair','direct'),('pair','wall'),('pair','fixed'),('pair','peak'),('wall','fixed'),('wall','peak')]:
            d=np.array([r[a]-r[b] for r in blocks])
            diff=d.mean()
            half=t.ppf(.975,7)*d.std(ddof=1)/np.sqrt(8)
            comps.append(dict(contrast=a+' - '+b,mean=diff,lo=diff-half,hi=diff+half,positive=int((d>0).sum()),minimum=d.min(),maximum=d.max()))
        save('isolated_differences',comps)
        pilot=raw('order')
        z='010001101'
        print('Order contrast',collections.Counter(np.sign(sum((x!=u)-(x!=v) for x,u,v in zip(w,z[::-1],z))) for w in pilot))
        prep=[]
        for k in ['order']+list(CAL):
            words=raw(k)
            ex=[0,2,3,7] if k=='order' else CAL[k]['excite']
            for q in range(9):
                ones=sum(w[8-q]=='1' for w in words)
                prep.append(dict(block=k,q=q,prepared=int(q in ex),ones=ones,shots=len(words),p1=ones/len(words)))
        save('basis',prep)
        probes=[r for r in rows if r['round']=='p']
        for suff,blocks in [('_initial','cde'),('_complement','ghj'),('','cdeghj')]:
            diag=[r for r in rows if r['round'] in blocks]
            scores=[]
            for arm in ('wall','pair','direct','peak+'):
                rs=[r for r in diag if r['method']==arm]
                assert len(rs)==4*len(blocks) and len({(r['edge'],r['state']) for r in rs})==len(rs)
                f={'method':arm}
                for state in ('z+','z-','x+','x-','y+','y-'):
                    hit=[r['score'] for r in rs if r['state']==state]
                    assert len(hit)==2*len(blocks)//3
                    f[state]=np.mean(hit)
                f['mean']=np.mean(list(f.values())[1:])
                scores.append(f)
            save('probes'+suff,scores)
        print('State projections',[(r['method'],r['mean']) for r in scores])
        distributions=aggregate(probes,'key')
        for r in distributions:
            probs=at(ROOT/'ideal.json')[r['method']]['grid_probabilities']
            r['TVD']=sum(abs(r['n'+w]/r['shots']-p) for w,p in zip(('00','01','10','11'),probs))/2
        save('prefixes',distributions)
        phase=aggregate([r for r in rows if r['round']=='f'],'key')
        for r in phase:r['ideal']={'same20':1.,'same110':1.,'diff90':.5,'diff180':0.}[r['method']]
        save('axis',phase)
        print('Two-axis phase response',[(r['method'],r['score']) for r in phase])
        print('Midpoint and prefix total variation',[(r['method'],r['TVD']) for r in distributions])
if __name__=='__main__':analyze()
