"""Offline four-answer evidence test. No live apparatus or security certification."""
import itertools as it, numpy as np,math,csv,json
from pathlib import Path
from scipy.optimize import minimize_scalar
from scipy.special import logsumexp
from response import cells,score,pwin
N=960000
R=50000
L=1<<18
LEV=128
# floor(log2((459+16k)/512)*L), calculated without a floating-point threshold
points=np.array([pow(459+16*k,L).bit_length()-1-9*L for k in range(5)],dtype=np.int64)
K=np.arange(5);exact=np.log2((459+16*K)/512)
assert np.all(points/L<=exact)and np.all(exact-points/L<1/L)
def accepted(counts):
 c=np.asarray(counts)
 return (c.shape==(5,) and np.issubdtype(c.dtype,np.integer) and bool(np.all((0<=c)&(c<=N)))
         and sum(map(int,c))==N and sum(int(n)*int(l) for n,l in zip(c,points))>=LEV*L)
def out(w,y):return sum(((w>>(2*j+((y>>j)&1)))&1)<<j for j in range(4))
def order(d):
 return d.bit_count(),sum(int((d>>(2*j)&3)==3)for j in range(4))
def build():
 Q=[0,140,180,56];C=[232,227,111,100,86,93,209,218]
 D=[sum(((((h&i).bit_count()&1)^b)<<j) for j,i in enumerate([0,1,2,4,3,7,5,6]))for h in range(8)for b in (0,1)]
 def index(z,B):return min(range(len(B)),key=lambda j:order(z^B[j]))
 enc=[];plain=[]
 for s in range(256):
  i=min(range(4),key=lambda i:((s^Q[i])&252).bit_count())
  enc.append([2*i+((s&1)^a)if ((s^Q[i])&252).bit_count()<2 else 8+index(s,C)for a in range(2)])
  plain.append(index(s,D))
 E=np.array(enc);A=np.array(plain)
 Y=np.array([[out(s,y)for y in range(16)]for s in range(256)])
 B=np.array([[[((out(Q[m>>1],y)&14)|((m&1)^b)) if m<8 else out(C[m-8],y)
                for b in range(2)]for y in range(16)]for m in range(16)])
 assert E.min()==0 and E.max()==15 and E.shape==(256,2) and B.shape==(16,16,2)
 return E,B,A,Y[D],Y
E,B,A,D,Y=build();correct=np.array([4-i.bit_count()for i in range(16)])
def exact_cases():
 X=np.zeros((2,4,5),int);classic=np.zeros(5,int)
 # Test public rotation explicitly. Inputs and selectors are cyclically permuted together.
 for j in range(4):
  for u,v in it.product(range(256),range(16)):
   s=((u>>(2*j))|(u<<(8-2*j)))&255;y=((v>>j)|(v<<(4-j)))&15
   x=(s^(s>>1))&1;z=y&1
   assert Y[s,y]==(((Y[u,v]>>j)|(Y[u,v]<<(4-j)))&15)
   classic[correct[Y[s,y]^D[A[s],y]]]+=1
   for a,b in it.product(range(2),repeat=2):
    k=correct[Y[s,y]^B[E[s,a],y,b]];w=int(a^b==x*z)
    X[w,2*x+z,k]+=1
 # Direct decisions vary with the conditional word population. The change from
 # a wrong parity to a right parity is exactly constant across the four cells.
 assert X.sum()==65536 and np.all(X.sum(2)==8192)
 assert np.all((X[1]-X[0])==(X[1,0]-X[0,0]))
 P=X.sum(1)/X.sum((1,2),keepdims=False)[:,None]
 assert np.allclose(P@K/4,[score(0),score(1)])
 C=classic/classic.sum()
 assert C@K/4==53/64 and C[-1]==108/256
 return P,C
def fn_bound(prob,n=N):
 # Under the explicitly iid alternative only. Chernoff upper bound for missing the target.
 w=points/L
 if n*(prob@w)<=LEV:return 1.
 live=prob>0
 def log_bound(s):return LEV*s+n*logsumexp(np.log(prob[live])-s*w[live])
 opt=minimize_scalar(log_bound,bounds=(0.,100.),method='bounded')
 return math.exp(min(0,opt.fun))
def single(name,p,rng):
 # Individual local simulation. Both station functions are lookup tables with separate inputs.
 counts=np.zeros(5,'int64')
 for i in range(N//24000):
  n=24000;s=rng.integers(256,size=n);y=rng.integers(16,size=n)
  rot=rng.integers(4,size=n)
  s=((s>>(2*rot))|(s<<(8-2*rot)))&255;y=((y>>rot)|(y<<(4-rot)))&15
  if name=='classical':
   got=D[A[s],y]
  else:
   x=(s^(s>>1))&1;z=y&1
   if name=='local':a=np.zeros(n,int);b=a.copy()
   else:
    # A central simulation of the correlation, never a device-independent demonstration.
    a=rng.integers(2,size=n);b=a^(x*z)^(rng.random(n)>=p)
   got=B[E[s,a],y,b]
  counts+=np.bincount(correct[Y[s,y]^got],minlength=5)
 assert counts.sum()==N
 return counts
def main():
 P,C=exact_cases();ref=494659/600000;null=pwin(cells('c'))
 rng=np.random.default_rng(6026120);rows=[];records={}
 for name,p in [('classical',None),('local',.75),('omitted',null),('near',.8),('prior_minus_1pp',ref-.01),('V_fit',ref),('ideal',.5+math.sqrt(2)/4),('central',1.)]:
  prob=C.copy() if p is None else P[0]*(1-p)+P[1]*p
  counts=rng.multinomial(N,prob,size=R)
  scaled=counts@points;passing=int(sum(scaled>=LEV*L))
  c=single(name,p,rng)
  for t in counts[:50]:assert accepted(t)==(t@points>=LEV*L)
  assert abs(c@K/(4*N)-prob@K/4)<.002
  records[name]=[int(k)for k in c]
  rows.append(dict(model=name,p=p,mean=prob@K/4,trial_mean=c@K/(4*N),trial_pass=accepted(c),
          expected_log2=N*(prob@points)/L,observed_log2=c@points/L,passes=passing,sessions=R,iid_miss_bound=fn_bound(prob),**{f'prob_{j}':pr for j,pr in enumerate(prob)}))
 assert not accepted(records['classical']) and accepted(records['V_fit']) and accepted(records['central'])
 assert not accepted([0]*5) and not accepted([0,0,0,0,N+1])
 # Keep all four answers scored. Unlike killing a session, this assumes independent loss of entire answers scored zero.
 misses=[]
 for frac in [0,.0005,.001,.002,.003,.004,.005]:
  prob=(P[0]*(1-ref)+P[1]*ref)*(1-frac);prob[0]+=frac
  sim=rng.multinomial(N,prob,size=R)
  misses.append(dict(fraction=frac,rate=prob@K/4,mean_log2=N*prob@points/L,frequency=np.mean(sim@points>=LEV*L),iid_miss_bound=fn_bound(prob)))
 profile=P[0]*(1-ref)+P[1]*ref
 lo,hi=0,N
 while hi-lo>1:
  i=(hi+lo)//2
  if fn_bound(profile,i)<.01:hi=i
  else:lo=i
 report=dict(fixed=N,lower_log_units=points.tolist(),scale=L,level=LEV,score_laws=P.tolist(),classical=C.tolist(),
        direct=records,smallest_n_for_1pct_chernoff=hi,conditional_null_bound=2**(-LEV),max_rounding_loss=N/L)
 Path('witness.json').write_text(json.dumps(report,indent=2)+'\n')
 for name,items in [('witness.csv',rows),('missing.csv',misses)]:
  with open(name,'w',newline='')as f:
   w=csv.DictWriter(f,fieldnames=items[0],lineterminator='\n');w.writeheader();w.writerows(items)
 print('laws',P,C,'threshold',hi)
 for r in rows:print(r['model'],r['mean'],r['expected_log2'],r['passes'],r['trial_pass'],r['iid_miss_bound'])
if __name__=='__main__':main()
