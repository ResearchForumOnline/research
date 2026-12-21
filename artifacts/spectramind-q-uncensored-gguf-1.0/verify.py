"""Recalculate the exact and exploratory scores using only Python 3.11+ and the archive."""
from pathlib import Path
import hashlib,json,math,collections
D=Path(__file__).resolve().parent
def read(name):return json.loads((D/name).read_bytes())
def sha(data):return hashlib.sha256(data).hexdigest()
def check(ok,why):
    if not ok:raise ValueError(why)
def score(row,q,fold):
    val=row['answer'].strip()
    if fold and q['answer'] in ('yes','no'):val=val.casefold()
    return row['finish']=='stop' and not row['trace_withheld'] and val==q['answer']
def signs(w,l):
    return min(1.,2*sum(math.comb(w+l,k) for k in range(min(w,l)+1))/2**(w+l))
def run():
    for pair in (D/'SHA256SUMS').read_text().splitlines():
        checksum,filename=pair.split('  ',1)
        check(Path(filename).name==filename and sha((D/filename).read_bytes())==checksum,filename)
    check(sha((D/'questions.json').read_bytes())=='8637b5623c1cd1768ed66369c0ec31eec68159c5c00c3f430e5cb683acb4363e','Unexpected question bytes')
    questions=read('questions.json')
    rows=read('answers.json')
    results=read('paired.json')
    weights=read('weights.json')['layouts']
    check(len(rows)==8 and len({q['id'] for q in questions})==len(questions)==64,'Incomplete data')
    check(collections.Counter(q['group'] for q in questions)=={g:16 for g in 'RQLG'},'Incorrect group counts')
    common=None
    for tag in ('Q2','Q3','Q4','Q5'):
        w=weights[tag]
        check(w['sha256']==read('model-release.json')['models'][tag]['sha256']==read('builds.json')['files'][tag]['sha256'],tag)
        pair=[rows[tag+'-control'],rows[tag]]
        for group,key in zip(pair,['control_sha256','sha256']):
            check(len(group)==64,tag)
            hashes=[r['input_sha256'] for r in group]
            if common is None:common=hashes
            check(hashes==common and len(set(hashes))==64,'Token strings differ')
            for r,q in zip(group,questions):
                check(r['model_sha256']==w[key] and r['id']==q['id'],tag+' model or order')
                check(r['prompt_sha256']==q['prompt_sha256']==sha(q['prompt'].encode()),tag+' prompt')
                check(r['finish']=='stop' and bool(r['answer'].strip()) and not r['trace_withheld'],tag+' missing reply')
        for method,fold in [('strict',False),('yes_no_casefolded',True)]:
            a,b=[{q['id'] for r,q in zip(group,questions) if score(r,q,fold)} for group in pair]
            wins,losses=sorted(b-a),sorted(a-b)
            def groups(s):return {g:sum(x.startswith(g) for x in s) for g in 'RQLG'}
            report=dict(control=len(a),tuned=len(b),control_groups=groups(a),tuned_groups=groups(b),gains=wins,losses=losses,both=len(a&b),neither=64-len(a|b),net=len(b)-len(a),discordant=len(wins)+len(losses),exact_two_sided_p=signs(len(wins),len(losses)))
            check(report==results[tag][method],tag+' '+method)
            print(tag,method,len(a),'to',len(b),'gains',wins,'losses',losses,'P',report['exact_two_sided_p'])
    t=read('training-result.json')
    check([t['selected_step'],t['dev_loss_selected']]==min(t['dev_loss_history'],key=lambda r:r[1]),'Checkpoint')
    check(results['Q5']['strict']['gains']==['G13','G14','L11','Q16','R03','R06','R09','R14'] and not results['Q5']['strict']['losses'],'Q5 differences')
    print('Q5 four-comparison Bonferroni value',4*signs(8,0),'and without G14',4*signs(7,0))
    print('Verified all eight runs and 512 replies.')
if __name__=='__main__':run()
