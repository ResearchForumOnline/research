"""Checks the selected rules and the planning arithmetic independently of the search."""
import numpy as np,json,csv,math,hashlib,itertools
from pathlib import Path as P
from scipy.stats import norm
from scipy.special import logsumexp
from response import cells,symmetric,project
def read(name):return json.loads(P(name+'.json').read_bytes())
def readcsv(name):return list(csv.DictReader(P(name+'.csv').open()))
p=494659/600000;reference=(95+14*p)/128
assert __debug__
for name,sha in [('PLAN.md','DA225B261F7CA39EB436CF99D3CB486A7DDC4D746A289D22CDD1DCD80DD249F2'),('CHALLENGE.md','49008AA003592546D45C411856C8967C823D0EA983D0B28F40C369B1796AB706')]:
 assert hashlib.sha256(P(name).read_bytes()).hexdigest().upper()==sha
prior=readcsv('prior')
assert len(prior)==96 and len({r['label']for r in prior})==96
for r in prior:
 assert sum(int(r[x])for x in ['n00','n01','n10','n11'])==int(r['n'])==25000
 assert sum(int(r['n'+str(a)+str(a^(int(r['x'])*int(r['y'])))])for a in [0,1])==int(r['wins'])
b=[r for r in prior if r['arm']=='b']
assert sum(int(r['wins'])for r in b)==494659 and sum(int(r['correct'])for r in b)==1997586
assert sum(int(r['complete'])for r in b)==259555 and len(b)==24
e=project(cells(blocks=range(3)));l=project(cells(blocks=range(3,6)));h=symmetric(p)
search=read('search')
for name,test in [('balanced',h),('early',l),('late',e),('full',h)]:
 r=np.load('rule-'+name+'.npz')
 x,m,y,ans=r['x'],r['m'],r['y'],r['response']
 score=0.;prob=0.
 for s,t,a,bb in itertools.product(range(256),range(16),range(2),range(2)):
  msg=m[s,a];assert 0<=msg<16
  wt=test[x[s],y[msg,t],a,bb]
  good=sum(int(ans[msg,t,bb,j]==1-2*((s>>(2*j+((t>>j)&1)))&1))for j in range(4))
  score+=wt*good;prob+=wt
 assert abs(prob-4096)<1e-7 and abs(score/16384-search[name]['test'])<1e-10
 assert abs(search[name]['best']-search[name]['reference'])<1e-10
 assert abs(search[name]['test']-search[name]['test_reference'])<1e-10
s=read('physical');sim=readcsv('power')
assert not s['circuit_gate'] and len(sim)==16 and sum(r['trials']for r in search.values())==len(readcsv('search'))==12000
mid=float(next(r['parity']for r in sim if r['model']=='central_sensitivity'))
# Approximate optimal allocation under independent Bernoulli count differences.
# A sensitivity, no model-free upper bound on the power of all possible designs.
s0=math.sqrt(p*(1-p));s1=math.sqrt(mid*(1-mid));z=norm.ppf(.95)
power=lambda n:norm.cdf((mid-p)*math.sqrt(n)/(s0+s1)-z)
n80=math.ceil(((s0+s1)*(z+norm.ppf(.8))/(mid-p))**2)
# Stored V pre-matched A and B profiles, block scatter only.
v=np.zeros((6,2))
for r in prior:
 if r['arm'] in 'ab':v[int(r['block']),int(r['arm']=='b')]+=int(r['wins'])/100000
# Verify the evidence factors from exact rational arithmetic and the chosen integer rounding.
w=read('witness');C=np.array(w['classical']);Q=np.array(w['score_laws']);logs=np.array(w['lower_log_units']);scale=w['scale']
for k,i in enumerate(logs):
 assert 512*(1+(k/4-53/64)/8)==459+16*k
 assert math.floor(math.log2((459+16*k)/512)*scale)==int(i)
assert abs(C@(1+(np.arange(5)/4-53/64)/8)-1)<1e-15
assert abs(C@np.arange(5)/4-53/64)<1e-15
assert np.array_equal(Q*256,[[0,0,66,132,58],[0,0,18,116,122]])
assert w['fixed']==960000 and w['level']==128
# Re-evaluate a fixed exponent (no optimizer) for a conservative iid miss bound.
mass=(1-p)*Q[0]+p*Q[1];slope=.5
val=math.exp(128*slope+960000*math.log(float(mass@np.exp(-slope*logs/scale))))
assert val<1e-18
for row in readcsv('witness'):
 assert sum(w['direct'][row['model']])==960000
 assert (w['direct'][row['model']]@logs>=128*scale)==(row['trial_pass']=='True')
cases=read('custody')
assert cases['records']==512 and all(c==512 for c in cases['checks'].values())
cert=read('integer')
assert sum(k[1] for k in cert['checks'].values())==772689 and all(i[-1]<cert['goal']for i in cert['checks'].values())
out=dict(power_without_controls=power(2400000),power_normal_active=power(1920000),min_active_normal=n80,
 observed_block_delta_sd=np.std(v[:,1]-v[:,0],ddof=1),prior_b_block_sd=np.std(v[:,1],ddof=1),
 v_fit_chernoff_fixed=val,independent_eval=True,additional_hardware_shots=0,hardware_decision='hold')
P('crosscheck.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
