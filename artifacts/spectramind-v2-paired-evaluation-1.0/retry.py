"""Repeat the 15 capped reference-template items under two fixed budgets. Local model only."""
from pathlib import Path
import sys, argparse, json, hashlib, zipfile, importlib, tempfile
from statistics import median
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('exe',type=Path)
p.add_argument('weights',type=Path,help='Directory containing the two original Unsloth UD-IQ3_S shards')
p.add_argument('archive',type=Path,help='Unchanged pinned SpectraMind v2 reproduction.zip')
p.add_argument('--out',type=Path,default=Path('repeat-local.json'))
args=p.parse_args()
assert __debug__ and hashlib.sha256(args.archive.read_bytes()).hexdigest()=='5884dc9b5cfa81b1d1218ae202f6d139a5eb552dc1cbd223574f42da80ac8a27'
with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(args.archive) as z:
    def load(n):return json.loads(z.read(n+'.json'))
    spec=load('release-suite')
    parent=load('basefiles')
    for f in parent:assert (args.weights/f['name']).stat().st_size==f['size']
    old={t['id']:t for t in load('scores/Context-release-suite-graded')['items'] if t['stop']=='length'}
    selected=[q for q in spec['cases'] if q['id'] in old]
    assert len(selected)==15 and spec['max_tokens']==42 and not any(q['group']=='tools' for q in selected)
    for file in ('run_comparison.py','grade.py','research-template.jinja'):(Path(tmp)/file).write_bytes(z.read(file))
    sys.path.insert(0,tmp)
    from run_comparison import server,ask,dump,read,sha
    from grade import grade
    chat=Path(tmp)/'research-template.jinja'
    assert sha(chat)=='e1575ed2ff47b7829d5efcdf784e422b6a1e62bb7bf43fc3a3b867b1d585c1ad'
    plan=[(q,n) for i,q in enumerate(selected) for n in ((42,126) if i%2==0 else (126,42))]
    data=dict(engine=sha(args.exe),template=sha(chat),archive=sha(args.archive),order=[[q['id'],n] for q,n in plan],rows=[])
    if args.out.exists():
        prev=read(args.out)
        assert {**prev,'rows':[]}==data
        data=prev
    with server(args.exe,args.weights/parent[0]['name'],'repeat-runtime.log',['--chat-template-file',str(chat)]) as (port,key):
        ask(port,key,dict(id='warm',group='warmup',prompt='Return the single digit 8.',accept='8'),spec)
        for q,n in plan[len(data['rows']):]:
            row=ask(port,key,q,dict(spec,max_tokens=n))
            row.update(budget=n,passed=grade(q,row))
            assert not row['calls']
            data['rows'].append(row)
            dump(args.out,data)
            print(row['id'],n,row['finish'],row['passed'],flush=True)
    for n in [42,126]:
        rows=[r for r in data['rows'] if r['budget']==n]
        print(n,'passes',sum(r['passed']for r in rows),'complete',sum(r['finish']=='stop' for r in rows),'median s',median(r['seconds']for r in rows))
