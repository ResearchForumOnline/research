"""Secondary audit of answer equivalence after errors were seen. Preserves the original score files."""
from pathlib import Path
import json,re,sys
from grade import trim,read,grade
def equivalent(q,r):
    raw=grade(q,r)
    t=trim(r['content'])
    if q['id'] in ('F19','F20','re18') and raw:
        first=re.search(r'\b(enter|seal|emerge)\b',t,re.I)
        if first:return first[1].lower()=={'F19':'enter','F20':'seal','re18':'emerge'}[q['id']]
    if raw!=False:return raw
    # Exact integer-valued decimals and simple zero / one equivalents.
    targets={'qu25':1,'qu26':1,'qu27':0,'re19':1,'re23':0,'F24':1,'F25':0}
    if q['id'] in targets and re.fullmatch(r'[+]?[01]\.0+[.]?',t):
        return int(t.lstrip('+')[0])==targets[q['id']]
    if q['id']=='F08':
        # The original expression consumed one extra character before the first hyphen.
        return bool(re.search(r'\bdifferences?[- ]in[- ]differences?\b',t,re.I))
    if q['id']=='F26':
        # Accept trailing zeroes, .3, and 0.3 with a conventional sign.
        return bool(re.search(r'(?:^|=\s*)\+?0?\.30*[.]?$',t))
    if q['id']=='F18':
        # Accept comma-separated answers with variable labels, in order.
        return bool(re.fullmatch(r'(?:(?:η|eta)\s*=\s*)?4\s*,\s*(?:Q\s*=\s*)?13[.]?',t,re.I))
    if q['id']=='re22':
        m=re.fullmatch(r'(?:Q\s*=\s*)?(\d+)\s*/\s*(\d+)[.]?',t,re.I)
        return bool(m and int(m[2])>0 and int(m[1])==11*int(m[2]))
    if q['id']=='F27':
        # A correct closing result may follow intermediate arithmetic.
        return bool(re.search(r'=\s*383[.]?$',t))
    return False
def check(label,suite):
    graded=read(label+'-'+suite+'-graded.json')
    cases=read(suite+'.json')['cases']
    data=read(label+(''if suite=='comparison'else '-'+suite)+'-answers.json')
    assert len(data['rows'])==len(cases)==len(graded['items'])
    corrected=[]
    for q,r,score in zip(cases,data['rows'],graded['items']):
        assert q['id']==r['id']==score['id'] and grade(q,r)==score['passed']
        if equivalent(q,r)!=score['passed']:
            corrected.append(dict(id=q['id'],answer=r['content'],change=-1 if score['passed'] else 1,matched='leading answer contradicts key' if score['passed'] else 'equivalent'))
    v=graded['metrics']['total']
    return dict(fixed=v['score'],relaxed=v['score']+sum(z['change'] for z in corrected),total=v['cases'],secondary_only=corrected)
if __name__=='__main__':
    out={}
    for label in sys.argv[1:] or ['Qwen4','ResearchV2','Candidate','Final','Context']:
        out[label]={}
        for suite in ['comparison','release-suite']:
            if Path(label+'-'+suite+'-graded.json').is_file():
                out[label][suite]=check(label,suite)
                d=out[label][suite]
                print(label,suite,d['fixed'],d['relaxed'],[e['id'] for e in d['secondary_only']])
    Path('secondary-audit.json').write_bytes((json.dumps(out,indent=2,ensure_ascii=False)+'\n').encode())
