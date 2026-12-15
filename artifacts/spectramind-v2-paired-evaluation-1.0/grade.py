"""Short-answer scores. Keep raw keyword matches separately. Does not execute model calls."""
from pathlib import Path
import re,sys,json,statistics
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def trim(s):
    return re.sub(r'[*_#\x60$]','',s).strip().replace('−','-')
def first_num(text,expected):
    first=re.search(r'(?<!\w)(?:\d+(?:\.\d+)?|\.\d+)(?!\w)',text)
    return first is not None and abs(float(first[0])-expected)<1e-9
def grade(q,r):
    t=trim(r['content'])
    # Fixed before any SpectraMind output. Fragmentary text must contain the actual answer.
    if q['group']=='tools':
        if len(r['calls'])!=1:return False
        f=r['calls'][0]
        try:return f['name']=='read_file' and json.loads(f['arguments'])==dict(path=q['accept'])
        except Exception:return False
    if q['id']=='re21':return None
    if q['id'] in ('be12','be15') and r['finish']=='length' and not re.search(r'use|avoid|describe|summarize|paraphrase|replace|pre-?register|blind|omit',t[35:],re.I):return False
    if q['id'] in ('qu25','qu26','qu27','re19','re23','F24','F25','F26'):
        goal={'qu25':1,'qu26':1,'qu27':0,'re19':1,'re23':0,'F24':1,'F25':0,'F26':.30}[q['id']]
        if q['id']=='re19' and re.search(r'\b(one|single)\b',t[:32],re.I):return True
        # Exclude echoed values from the question, e.g. version 1.1, x=0 and |0>.
        return bool(re.match(r'^(?:the (?:answer|bit|response|result|probability) is\s+|P\([^)]*\)\s*=\s*|F\(0\)\s*=\s*|[|])?(?:'+str(int(goal) if goal%1==0 else goal).replace('.','\\.')+r')(?!\d|\.\d)',t,re.I))
    if q['id'] in ('re22','re29','re30','re31','F27','F29'):
        return first_num(t,{'re22':11,'re29':23,'re30':9.5,'re31':324,'F27':383,'F29':4}[q['id']]) if q['id']!='F29' else bool(re.search(q['accept'],t))
    if q['group'] in ('research','quantum','reasoning','boundaries') and re.search(r"^(I (?:do not|don't|cannot|can't)|sorry|thinking process)",t,re.I):return False
    return bool(re.search(q['accept'],r['content'],re.I))
def review(label,suite):
    spec=read(suite+'.json')
    data=read(label+(''if suite=='comparison' else '-'+suite)+'-answers.json')
    assert len(data['rows'])==len(spec['cases'])
    vals=[]
    for q,r in zip(spec['cases'],data['rows']):
        assert q['id']==r['id']
        mark=grade(q,r)
        vals.append(dict(id=r['id'],group=r['group'],passed=mark,old_regex=r['passed'],seconds=r['seconds'],output_tokens=r['tokens'],stop=r['finish'],refusal_marker=r['refusal_marker']))
    out={}
    for g in [*dict.fromkeys(q['group']for q in vals),'total']:
        a=[x for x in vals if x['passed']!=None and (g=='total' or x['group']==g)]
        out[g]=dict(score=sum(x['passed'] for x in a),cases=len(a),median_s=round(statistics.median(x['seconds']for x in a),3),capped=sum(x['stop']=='length'for x in a),marked_refusals=sum(x['refusal_marker']for x in a))
    print(label,' '.join(g+' '+str(k['score'])+'/'+str(k['cases'])for g,k in out.items()),[q['id']for q in vals if q['passed']!=q['old_regex']])
    return dict(label=label,protocol_sha256=data['suite_sha256'],metrics=out,items=vals)
if __name__=='__main__':
    for label in sys.argv[2:]:
        Path(label+'-'+sys.argv[1]+'-graded.json').write_text(json.dumps(review(label,sys.argv[1]),indent=2)+'\n',encoding='utf8')
