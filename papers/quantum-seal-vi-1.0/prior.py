"""Recompute V from its stored job returns, with no job submission or network access."""
import csv, json, sys, os
from pathlib import Path as P
root=P(__file__).resolve().parent
prior=P(sys.argv[1] if len(sys.argv)>1 else root.parent/'seal5/routes').resolve()
os.chdir(prior)
sys.path.insert(0,str(prior))
from verify_records import inventory,getcell
from compare import decisions, exact
from model import schedule,score4,BASE
import numpy as np
inv=inventory();exact()
records=[]
for name in sorted(inv[0]):
 row,a,b=getcell(name,inv)
 assert row["marker_ok"]
 j=row['setting'];x,y=divmod(j,2)
 hits=decisions(schedule(row['block'],j),a,b)
 counts=np.bincount((2*a+b).astype(int),minlength=4)
 records.append([name,name[0],row['block'],j,x,y,*counts,len(a),row['wins'],int(hits["split"].sum()),int(hits["split"].all(1).sum()),int(hits["classic"].sum())])
assert len(records)==96 and sum(r[10] for r in records)==2400000
with (root/'prior.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('label arm block cell x y n00 n01 n10 n11 n wins correct complete classic'.split());w.writerows(records)
for a in 'abcd':
 n,w,c,j,t=map(int,np.array([r[10:]for r in records if r[1]==a]).sum(0))
 assert n==600000
 print(a,n,w,score4(w/n),c,c/(4*n),j,t)
 if a=='b':
  assert w==494659 and c==1997586 and j==259555
print('Verified 96 existing Tuna-9 jobs and six scoring methods on each fixed case. Zero new shots.')
