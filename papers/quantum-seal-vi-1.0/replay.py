"""Offline reproduction. A scratch directory keeps the release unchanged."""
from pathlib import Path as P
import json,hashlib,sys,os,tempfile,subprocess as sp,shutil
S=P(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if not __debug__:raise SystemExit('Enable Python assertions.')
 assert not sys.argv[1:] or sys.argv[1:]==['--fast']
 assert H(S/'prior.csv')=='26ee599b556c8eb7210fb3f7f297c530263eb01b4c02c801842c4f73f3bbbafb'
 if (S/'SHA256SUMS.txt').exists():
  for line in (S/'SHA256SUMS.txt').read_text().splitlines():
   check,name=line.split('  ',1)
   assert (S/name).resolve().is_relative_to(S)and H(S/name)==check,name
 with tempfile.TemporaryDirectory(prefix='seal-vi-')as tmp:
  d=P(tmp)
  for n in ['movable.py','response.py','integer_check.py','witness.py','custody.py','physical.py','crosscheck.py','PLAN.md','CHALLENGE.md','prior.csv']:
   shutil.copyfile(S/n,d/n)
  env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
  code=[['movable.py'],['movable.py','0.826'],['integer_check.py'],['response.py','300']]
  if '--fast'in sys.argv:
   code=[]
   for n in ['integer.json','search.csv','search.json',*[x.name for x in S.glob('rule-*.npz')]]:
    shutil.copyfile(S/n,d/n)
   print('Fast mode: retained search, trained rules and certificate. Recomputing other results.')
  for args in code+[['physical.py'],['witness.py'],['custody.py'],['crosscheck.py']]:
   print('Reproducing',args,flush=True)
   sp.run([sys.executable,'-B',*args],cwd=d,env=env,check=True)
  def near(x,y):
   if type(x)!=type(y):return False
   if isinstance(x,dict):return set(x)==set(y) and all(near(x[k],y[k])for k in x)
   if isinstance(x,list):return len(x)==len(y)and all(near(i,j)for i,j in zip(x,y))
   if isinstance(x,float):return abs(x-y)<1e-9
   return x==y
  for file in d.glob('*.json'):
   assert near(json.loads(file.read_bytes()),json.loads((S/file.name).read_bytes())),file.name
  import numpy as np,csv
  for p in d.glob('*.csv'):
   l,r=[list(csv.reader(f.open()))for f in [p,S/p.name]]
   assert len(l)==len(r)and l[0]==r[0]
   for a,b in zip(l[1:],r[1:]):
    assert len(a)==len(b)
    for x,y in zip(a,b):assert x==y or abs(float(x)-float(y))<1.e-9,(p.name,x,y)
  assert len(list((d/'circuits').glob('*.cq')))==16
  for file in (d/'circuits').glob('*.cq'):assert H(file)==H(S/'circuits'/file.name)
  for file in d.glob('rule*.npz'):
   with np.load(file) as a,np.load(S/file.name)as b:
    assert all(np.array_equal(a[key],b[key])for key in a.files)
 print('PASS. Offline checks only. No new jobs.')
if __name__=='__main__':main()
