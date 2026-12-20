"""Joint search over marked pairs and independently tilted codebooks.
No network, key material or hardware. Float bounds with a guard band.
"""
import itertools as it,numpy as np,math,json,sys,functools as ft
from pathlib import Path
from time import perf_counter
p=float(sys.argv[1]) if len(sys.argv)>1 else 494659/600000
t=2*p-1;v=math.sqrt(2)*t
target=160+4*(28*t-16)
eps=1e-8
gap=lambda k:(k-4)*(28*t-16)
U=np.arange(256);H=np.array([j.bit_count() for j in range(256)],np.int16)
direct=H[U[:,None]^U];anchor=[(j,x)for j in range(4)for x in range(256)if x&(3<<(2*j))==0]
loc={a:j for j,a in enumerate(anchor)}
dist=np.array([H[(x^U)&(255^(3<<(2*j)))] for j,x in anchor])
par=np.array([((U^(U>>1))>>(2*j))&1 for j,x in anchor])
mask=lambda v:int.from_bytes(np.packbits(v,bitorder='little').tobytes(),'little')
balls=[mask(d<=1)for d in dist];db=[mask(d<=1)for d in direct]
def maps():
 for phase in it.permutations([1,2,3]):
  pi=(0,)+phase
  for flip in it.product((0,1),repeat=4):
   axis=[2*pi[i//2]+((i&1)^flip[i//2])for i in range(8)]
   words=[sum(((x>>i)&1)<<axis[i]for i in range(8))for x in range(256)]
   for b in range(4):
    yield [loc[pi[j],(words[x]^b)&(255^(3<<(2*pi[j])))]for j,x in anchor]
G=np.array(list(maps()),dtype=np.uint8)
assert G.shape==(384,256) and np.all(G[:,0]==0) and np.all(np.sort(G,axis=1)==U)
def canon(q):
 z=np.sort(G[:,q],axis=1)
 # All images of this anchored tuple begin with 0.
 n=len(q);a=z[:,1:]@np.array([256**i for i in reversed(range(n-1))],np.int64)
 return tuple(map(int,z[a.argmin()]))
@ft.lru_cache(None)
def single(d):
 # Cost of dropping d of 28 favoured words, 12 neighbours plus 2 centres per parity.
 return min(28*t-v*math.hypot(14-r,14-d+r)+max(r-12,0)+max(d-r-12,0)
            for r in range(max(0,d-14),min(14,d)+1))
@ft.lru_cache(None)
def loss(k,d):
 if k==0:return d
 return min(single(u)+loss(k-1,d-u) for u in range(1+min(28,d)))
def limit(k):
 base=256-28*k-9*(16-2*k)
 safe=lambda d:loss(k,d)+(base+d)*(1-v)*(k==8)
 i=0
 while i<=256 and safe(i)<=gap(k)+eps:i+=1
 assert all(single(j+1)>single(j) for j in range(28)) and i<=28
 return i-1
lim={k:limit(k) for k in range(5,9)}
def orbits():
 now={(0,):balls[0]}
 for n in range(2,9):
  guard=max(lim[i]for i in range(max(n,5),9))
  post={}
  for q,b in now.items():
   # Generate only lexicographically canonical extensions. A prefix of a
   # minimal sorted list under the stabilizer must be minimal as well.
   for a in range(q[-1]+1,256):
    z=b|balls[a]
    if 28*n-z.bit_count()>guard:continue
    new=q+(a,)
    if new==canon(new):post[new]=z
  now=post
  print('depth',n,'classes',len(now),'guard',guard,'sec',round(perf_counter()-start,1),flush=True)
  if n>=5:yield n,{q:b for q,b in now.items()if 28*n-b.bit_count()<=lim[n]}
def assess(q,union,stats,survivors):
 k=len(q);b=16-2*k
 Q=dist[list(q)].T; near=Q.min(1);P=par[list(q)].T
 rem=28*k-union.bit_count()
 # When c>q a nearest assisted template is preferable, independently of tilt.
 # Any assigned tie gains at most its coordinate secant from the mandatory counts.
 def upper(dc):
  eligible=(Q==near[:,None])&(near<dc)[:,None]
  forced=eligible.sum(1)==1
  M=np.array([((P==a)&eligible&forced[:,None]).sum(0)for a in (0,1)])
  R=np.array([((P==a)&eligible&~forced[:,None]).sum(0)for a in (0,1)])
  base=np.hypot(*M)
  slope=np.array([(np.hypot(M[a]+R[a],M[1-a])-base)/np.maximum(1,R[a])for a in [0,1]])
  gain=(eligible*(~forced[:,None])*np.where(P==0,slope[0],slope[1])).max(1).sum()
  return float(512-np.minimum(dc,near+1).sum()+v*(base.sum()+gain))
 def visit(cur,choices,rep,chosen):
  stats[0]+=1
  r=b-len(chosen)
  if not r:
   stats[1]+=1
   dc=direct[chosen].min(0) if chosen else np.full(256,9)
   aq=(near<=1)&(near<dc)
   direct_n=9*b-int(((dc<=1)&~aq).sum())
   q_n=28*k-int(aq.sum());assert q_n+direct_n==rep
   # Single-template bound includes omitted centres. Do not add them twice.
   if direct_n+loss(k,q_n)+np.maximum(0,np.minimum(dc,near+1-v)-2).sum()>gap(k)+eps:return
   stats[2]+=1
   ub=upper(dc);stats[3]=max(stats[3],ub)
   if ub>=target-eps:survivors.append((q,chosen,ub))
   return
  pool=sorted((m,i)for i in choices if (m:=(cur&db[i]).bit_count())<=lim[k]-rep)
  for pos in range(len(pool)-r+1):
   if sum(m for m,i in pool[pos:pos+r])+rep>lim[k]:break
   m,i=pool[pos]
   visit(cur|db[i],[h for _,h in pool[pos+1:]],rep+m,chosen+[i])
 visit(union,list(range(256)),rem,[])
if __name__=='__main__':
 start=perf_counter();print('p v target limits',p,v,target,lim,flush=True)
 report=dict(parity=p,visibility=v,target=target,limits=lim,results={})
 for k,m in orbits():
  st=[0,0,0,0.];cand=[]
  print('Checking',k,len(m),flush=True)
  for q,b in m.items():assess(q,b,st,cand)
  print(k,st,'potential',len(cand),cand[:1],round(perf_counter()-start,2),flush=True)
  report['results'][k]=dict(classes=len(m),mixed=sum(q[-1]>=64 for q in m),nodes=st[0],leaves=st[1],secants=st[2],max_secant=st[3],survivors=len(cand),examples=cand[:60])
  Path('mobile-'+str(round(p,9))+'.json').write_text(json.dumps(report,indent=2)+'\n')
