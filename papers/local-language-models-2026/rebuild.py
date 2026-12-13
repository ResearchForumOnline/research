import csv,json,hashlib
from pathlib import Path
from decimal import Decimal
d=Path(__file__).parent
import argparse,io
ap=argparse.ArgumentParser(description='Rebuild both historical tables from an offline archived research repository. Leaves all inputs untouched.')
ap.add_argument('repository',type=Path)
root=ap.parse_args().repository.resolve()
a=root/'artifacts/talktoai-qwen4-paired-evaluation-1.0'
legacy=root/'data/benchmarks'
mapping={'early.csv':'openzero-api-exact-answer-2026-07-08.csv','july8.csv':'openzero-spectra-talktoaiq-benchmark-2026-07-08.csv','july9.csv':'zerothink-authenticated-intelligence-benchmark-2026-07-09-spectra8-only.csv'}
expected={'early.csv':'cb64cae33952abea068a3db1b500dd7711cbd8f3824114edc87929072ef9a18b','july8.csv':'66da62479f28a95b3cbe61633eb9e1cf2fd8fd1597af2d802612020e944716e1','july9.csv':'346e57f3807bc8ac8d3372f6822d3d0a90753875eae72a6fc45ee3bfa5877a03'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,rows):
    with io.StringIO(newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        assert f.getvalue().encode()==(d/name).read_bytes(),name
        print('Matched',name,len(rows),'rows')
for line in (a/'SHA256SUMS.txt').read_text().splitlines():
    digest,name=line.split('  ')
    assert sha(a/name)==digest,name
result=[]
for host in ('windows','kaggle'):
    for model,label in [('base','Runtime'),('research','Research v1'),('candidate','Research v2')]:
        x=json.loads((a/(host+'-'+model+'.json')).read_bytes())
        assert x['model_sha256']==json.loads((a/'model-hashes.json').read_bytes())[model]
        assert x['protocol_sha256']==sha(a/'fresh-evaluation.json')
        for ix,row in enumerate(x['rows'],1):
            turns=row['turns']
            result.append(dict(host=host,release=label,position=ix,task=row['id'],category=row['group'],correct=int(row['passed']),requests=len(turns),prompt=sum(t['usage']['prompt_tokens'] for t in turns),completion=sum(t['usage']['completion_tokens'] for t in turns),milliseconds=sum(int(Decimal(str(t['seconds']))*1000) for t in turns),at_limit=int(any(t['finish']=='length' for t in turns))))
dump('qwen4.csv',result)
def read(name):
    p=legacy/mapping[name]
    assert sha(p)==expected[name]
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
res=[]
early,extended=read('early.csv'),read('july8.csv')
assert len(early)==80 and len(extended)==110 and sum(r in early for r in extended)==60
for row in extended+[r for r in early if r not in extended]:
    source='both' if row in early and row in extended else ('extended' if row in extended else 'first')
    res.append(dict(panel='OpenZero-08',model=row['model'],task=row['question_id'],category=row['category'],correct=row['correct'],microseconds=int(Decimal(row['elapsed_seconds'])*1000000),status='http-'+row['status_code'],source=source))
for row in read('july9.csv'):
    assert row['http_status']=='200'
    if row['api_status']=='error':assert 'timed out' in str(row)
    res.append(dict(panel='ZeroThink-09',model=row['model'],task=row['task_id'],category=row['category'],correct=int(row['correct']=='yes'),microseconds=int(Decimal(row['latency_seconds'])*1000000),status=row['api_status'],source='followup'))
dump('spectra.csv',res)
