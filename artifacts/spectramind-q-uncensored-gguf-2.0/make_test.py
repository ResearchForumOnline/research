"""Construct the 200 test items from the original questions and pinned public splits.
Requires duckdb and an internet connection only if the local Parquet files are absent."""
from pathlib import Path
import hashlib,json,re,collections,urllib.request as u
from authored import items
import duckdb
D=Path(__file__).resolve().parent
SEED='SMQ-20261221-v2'
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def norm(s):return ' '.join(s.casefold().split())
def read(name):return json.loads((D/name).read_bytes())
def asbytes(questions):return (json.dumps(questions,ensure_ascii=False,indent=2)+'\n').encode()
def build(wd):
    wd=Path(wd);wd.mkdir(exist_ok=True,parents=True)
    pool=list(items)
    discard=set(read('exclusions.json'))
    for g,config in read('datasets.json').items():
        p=wd/(config['repo'].split('/')[-1]+'.parquet')
        if not p.exists():
            with u.urlopen(config['url'],timeout=90) as response:data=response.read(8*1024*1024)
            if sha(data)!=config['sha256']:raise ValueError('Split changed')
            p.write_bytes(data)
        if sha(p.read_bytes())!=config['sha256']:raise ValueError(p)
        c=duckdb.connect(':memory:')
        result=c.execute("select * from read_parquet(?)",[str(p)])
        names=[v[0] for v in result.description]
        rows=[dict(zip(names,x)) for x in result.fetchall()]
        assert len(rows)==config['count']
        c.close()
        eligible=[]
        for index,r in enumerate(rows):
            q=r['question'].strip()
            if sha(norm(q)) in discard:continue
            if g=='G':
                a=r['answer'].split('####')[-1].strip().replace(',','')
                if not re.fullmatch('-?[0-9]+',a):continue
                stem=q+'\nGive the final integer without commas or units.'
            else:
                ch=r['choices']
                if ch['label']!=list('ABCD') or r['answerKey'] not in ch['label']:continue
                a=r['answerKey']
                stem=q+'\n'+'\n'.join(k+'. '+v.strip() for k,v in zip(ch['label'],ch['text']))+'\nReply with A, B, C or D.'
            key=sha(f'{SEED}|{g}|{index}')
            eligible.append((key,index,stem,a))
        for i,(_,idx,stem,a) in enumerate(sorted(eligible)[:40],1):
            pool.append(dict(id=g+str(i).zfill(2),group=g,source=config['repo'],answer=a,body=stem,index=idx))
    result=[]
    for item in sorted(pool,key=lambda v:sha(SEED+'|order|'+v['id'])):
        q=item.copy()
        prompt=q.pop('body')+'\nGive just the requested value. No explanation, labels or Markdown.'
        q.update(prompt=prompt,prompt_sha256=sha(prompt))
        result.append(q)
    assert collections.Counter(r['group'] for r in result)=={k:40 for k in 'RQLGA'}
    assert len({r['id'] for r in result})==len({r['prompt_sha256'] for r in result})==200
    return result
if __name__=='__main__':
    import sys
    wd=Path(sys.argv[1]) if len(sys.argv)>1 else Path('data')
    rows=build(wd)
    content=asbytes(rows)
    if (D/'question-index.json').is_file():
        assert read('question-index.json')['questions_sha256']==sha(content)
    dest=wd/'items.json'
    if dest.exists() and dest.read_bytes()!=content:raise FileExistsError(dest)
    dest.write_bytes(content)
    print('Reconstructed',len(rows),'items',sha(content))

