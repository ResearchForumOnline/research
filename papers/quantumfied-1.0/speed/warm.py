from pathlib import Path
import random,time,csv,json,statistics,subprocess,sys
d=Path(__file__).resolve().parent
assert __debug__
raw=(d/'fast.zm').read_text()
pre=raw[raw.index('        for j in range(16)'):raw.index('    for i in range(repeats)')]
pre='    let lut = zeros(16)\n'+'\n'.join(x[4:] for x in pre.splitlines())+'\n'
data=list(csv.DictReader((d/'commit.csv').open()))
nums=sorted({int(r['n']) for r in data})
assert nums==[0,21,120,141,160,181,280,301]
samples=[(n,idx%4) for idx,n in enumerate(nums)]*512
random.Random(77).shuffle(samples)
v,w=map(list,zip(*samples))
prefix='fn main(events: vec, expected: vec):\n'
loop='''    let sum = 0
    let failures = 0
    for i in range(len(events)):
        let n = events[i]
        let r = n&15
'''
step='''        r = 0
        for event in range(n):
            r = (r+1)&15
'''
end='''        failures += label!=expected[i]
        sum += label
    assert(failures==0)
    print(sum,failures)
'''
p=subprocess.Popen([str(Path(sys.argv[1]).resolve()),'bridge'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
tests={}
for batch in [False,True]:
 for cached in [False,True]:
  tag=('batch' if batch else 'stream')+('-v14' if cached else '-direct')
  src=prefix+(pre if cached else '')+loop+('' if batch else step)+'        let label = '+('lut[r]' if cached else '((r>>2)&2)+(r&1)')+'\n'+end
  (d/(tag+'.zm')).write_text(src,newline='\n')
  tests[tag]=json.dumps(dict(action='run',source=src,vectors=[v,w]))+'\n'
rng=random.Random(519)
scores={k:[] for k in tests}
try:
 with (d/'warm.csv').open('w',newline='') as f:
  writer=csv.writer(f);writer.writerow(['round','method','ms'])
  for rep in range(-2,41):
   for tag in rng.sample(list(tests),4):
    t=time.perf_counter_ns();p.stdin.write(tests[tag]);p.stdin.flush()
    msg=json.loads(p.stdout.readline());ms=(time.perf_counter_ns()-t)/1e6
    assert msg['ok'] and msg['output'].strip()=='6144 0',msg
    if rep>=0:writer.writerow([rep,tag,ms]);scores[tag].append(ms)
finally:p.stdin.close();p.wait()
for k,v in scores.items():print(k,statistics.median(v))
for mode in ['stream','batch']:print(mode,sum(a<b for a,b in zip(scores[mode+'-v14'],scores[mode+'-direct'])))
