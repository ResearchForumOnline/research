"""Recheck the distributed finite calculations in a writable extracted folder."""
import csv, hashlib, io, json, subprocess, sys, shutil
from pathlib import Path
if not __debug__ or sys.version_info < (3,10):
    raise SystemExit('Python 3.10+ with assertions enabled is required.')
p=Path(__file__).resolve().parent
node=shutil.which('node')
if node is None:raise SystemExit('Node.js required')
orig={}
for line in (p/'SHA256SUMS').read_text(encoding='ascii').splitlines():
    digest,name=line.split('  ',1)
    f=p/name
    assert f.resolve().is_relative_to(p)
    data=f.read_bytes()
    assert hashlib.sha256(data).hexdigest()==digest,name
    if f.suffix in ('.csv','.json'):orig[f]=data
for script in ('labels.py','joint.py','Directions/verify.py','Burst/verify.cjs','Burst/count_taps.cjs'):
    f=p/script
    cmd=[node] if f.suffix=='.cjs' else [sys.executable,'-I','-B','-X','utf8']
    print('\nRunning',script,flush=True)
    subprocess.run(cmd+[f.name],cwd=f.parent,check=True)
def read(f,b):
    if f.suffix=='.json':return json.loads(b)
    return list(csv.reader(io.StringIO(b.decode('utf-8-sig'))))
for f,v in orig.items():assert read(f,f.read_bytes())==read(f,v),f
J=json.loads((p/'joint-results.json').read_text())
L=json.loads((p/'label-results.json').read_text())
T=json.loads((p/'Burst/tap_counts.json').read_text())
assert L['partitions']==1 and L['edges']==328 and L['named_encoders']==720
assert T['layouts']==J['valid']==92160
assert J['four_adjacent']==T['anyFourConsecutiveSlots']['either']==9216
assert J['prefix']==T['slots0to3']['either']==2304
assert [r['start'] for r in T['byStart']]==list(range(11))
assert all(J['block_starts'].get(str(r['start']),0)==r['either'] for r in T['byStart'])
assert J['pair_span']==dict(zip(('10','11','12','13','14'),(80,64,96,128,128)))
A=read(p/'vocabulary.csv',(p/'vocabulary.csv').read_bytes())
B=read(p/'Directions/v14.csv',(p/'Directions/v14.csv').read_bytes())
assert [(r[0],r[A[0].index('V14')]) for r in A[1:]]==[(r[0],r[-1]) for r in B[1:]]
print('PASS. Table, result files, partitions and all 11 joint layout counts agree.')

