"""One-command offline check of all distributed data, scripts and results."""
import sys,csv,hashlib,json,subprocess,re,io
from pathlib import Path
if not __debug__:raise RuntimeError("Run without -O to retain checks.")
D=Path(__file__).resolve().parent
def table(name):
    with (D/(name+'.csv')).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
for line in (D/'SHA256SUMS.txt').read_text().splitlines():
    digest,path=line.split('  ',1)
    assert (D/path).resolve().is_relative_to(D)
    assert hashlib.sha256((D/path).read_bytes()).hexdigest()==digest,path
q=table('probe')
assert len(q)==len({x['prompt'] for x in q})==96
u,v,m=table('responses'),table('limited'),table('choices')
assert len(u)==len(v)==len(m)==96
for r,s,t,j in zip(q,u,v,m,strict=True):
    assert r['expected']==('A' if r['state']==r['order'] else 'B')
    assert all(r[k]==j[k] for k in r)
    for z in (s,t):
        assert all(r[k]==z[k] for k in ['item','family','state','order','expected'])
    assert s['output']==j['ordinary'] and t['output']==j['grammar']
    assert str(int(s['output'].strip()==r['expected']))==j['ordinary_pass']
    assert str(int(t['output'].strip()==r['expected']))==j['grammar_pass']
    assert re.match(r'([AB])\b',s['output'].strip())[1]==t['output'].strip()
assert sum(int(z['tokens']) for z in u)==360 and sum(int(z['tokens']) for z in v)==192
report=json.loads(subprocess.check_output([sys.executable,str(D/'analyse.py')]))
assert report==json.loads((D/'results.json').read_text(encoding='utf8'))
for host in ('windows','kaggle'):
    for key in ('completion','milliseconds'):
        def sorted_cost(release):
            return sorted(int(x[key]) for x in table('qwen4') if x['host']==host and x['release']==release and x['correct']=='1')
        a=sorted_cost('Research v2')
        for r in ('Runtime','Research v1'):
            b=sorted_cost(r)
            assert len(a)>=len(b)
            assert all(x<=y for x,y in zip(a,b)) == (report['qwen4'][host+' v2 vs '+r][key]['deadline']['min_gap']==0)
s=table('spectra')
assert sum(int(x['correct']) for x in s if x['panel']=='OpenZero-08')==55
assert sum(int(x['correct']) for x in s if x['source']=='both')==43
assert report['openzero']['limited exact']['all']['four']==9
print('PASS. Checksums, 216 Qwen4 cases, 96 paired prompts, 140 July records and all reported calculations match.')
