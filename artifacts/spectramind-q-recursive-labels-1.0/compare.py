"""Compare replayed public tables with archived rows. Only the two output folders are read."""
import csv,sys,math
from pathlib import Path
left,right=map(Path,sys.argv[1:])
def rows(folder,stem):
    with (folder/(stem+'.csv')).open(encoding='utf8',newline='')as f:
        return list(csv.reader(f))
names='curves folds paired predictions decomposition examples fixed_teacher fixed_choices mixture partitions schedules'.split()
n=0
for stem in names:
    a,b=(rows(p,stem)for p in [left,right])
    assert a[0]==b[0] and len(a)==len(b),stem
    for i,(expected,actual) in enumerate(zip(a[1:],b[1:]),start=2):
        assert len(expected)==len(a[0])==len(actual),(stem,i)
        for label,x,y in zip(a[0],expected,actual):
            if x==y:continue
            if ('.' not in x and 'e'not in x.lower())or not math.isclose(float(x),float(y),abs_tol=2e-7,rel_tol=0):
                raise ValueError((stem,i,label,x,y))
    n+=len(a)-1
    print(stem,len(a)-1,'rows OK')
print('Compared',n,'rows in',len(names),'tables. Counts and labels exact. Absolute tolerance for decimals 2e-7.')
