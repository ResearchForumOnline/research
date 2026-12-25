from pathlib import Path
import random,subprocess,statistics,time,sys,csv,json
d=Path(__file__).resolve().parent
z=Path(sys.argv[1]).resolve()
runs=[]
rng=random.Random(902)
names=['','Streaming E4','Previous local','Direct counter','V14 cache','V14 batch','Direct batch']
assert __debug__
for rep in range(-1,21):
 for m in rng.sample(range(1,7),6):
  start=time.perf_counter_ns()
  result=subprocess.check_output([z,'run',d/'fast.zmb',str(m),'4096'])
  ms=(time.perf_counter_ns()-start)/1e6
  assert result.strip()==b'CHECK 4096 6144 0'
  if rep>=0:runs.append([rep,m,names[m],ms])
with open(d/'times.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['round','mode','method','ms']);w.writerows(runs)
times={m:[r[-1] for r in runs if r[1]==m] for m in range(1,7)}
for m,v in times.items():print(m,names[m],round(statistics.median(v),3))
for m,n in [(4,2),(4,3),(5,6),(5,2)]:print(m,n,sum(a<b for a,b in zip(times[m],times[n])))
