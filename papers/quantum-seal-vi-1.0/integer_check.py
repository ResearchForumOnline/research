"""Independent integer bounds at p = 413/500. No rounded float can prune a branch.
Shares only the set of pair positions and the equivalence group with movable.py.
"""
from math import isqrt
from functools import lru_cache
import numpy as np,sys,json
from pathlib import Path
from movable import anchor,G
S=10**6;unit=250*S;t=163*S
goal=160*unit+4*(28*t-16*unit)
@lru_cache(None)
def lo(x,y):return isqrt(2*(x*x+y*y)*t*t)
def hi(x,y):
 a=lo(x,y);return a+int(a*a<2*(x*x+y*y)*t*t)
@lru_cache(None)
def one(d):
 return min(28*t-hi(14-i,14-j)+unit*(max(0,i-12)+max(0,j-12))
            for i in range(15)for j in range(15)if i+j==d)
@lru_cache(None)
def omit(k,d):
 return d*unit if not k else min(one(i)+omit(k-1,d-i)for i in range(min(d,28)+1))
def extra(k):return (k-4)*(28*t-16*unit)
def threshold(k):
 assert all(one(j+1)>one(j)for j in range(28))
 return max(d for d in range(28*k+9*(16-2*k)+1)if omit(k,d)+(32+d)*(unit-hi(1,0))*(k==8)<=extra(k))
lim={k:threshold(k)for k in range(5,9)}
assert lim=={5:3,6:8,7:14,8:12}
# Compute membership independently by flipping the six fixed bits, never the two free ones.
bit=[1<<s for s in range(256)]
def ball(s):return bit[s]+sum(bit[s^(1<<h)]for h in range(8))
D1=list(map(ball,range(256)));D2=[]
for s in range(256):
 b=D1[s]
 for j in range(8):b|=D1[s^(1<<j)]
 D2.append(b)
A0=[];A1=[];A2=[]
for j,x in anchor:
 masks=[0,0,0]
 for i in range(4):
  w=x|(i<<(2*j))
  masks[0]|=bit[w];masks[1]|=D1[w];masks[2]|=D2[w]
 assert [r.bit_count() for r in masks]==[4,28,88]
 A0.append(masks[0]);A1.append(masks[1]);A2.append(masks[2])
def canonical(tup):
 # Eliminate a tuple when any sorted transformed set is lexicographically smaller.
 z=np.sort(G[:,tup],axis=1)
 for col in range(1,len(tup)):
  if z[:,col].min()<tup[col]:return False
  z=z[z[:,col]==tup[col]]
 return True
# Check independently that the 384 images preserve entire marked faces.
assert len({bytes(row)for row in G})==384
# Check that each group generator is induced by an isometry on the binary words.
# Reconstruct a 256-vertex map from the images of the four faces through each vertex.
F=np.asarray([[k for k,b in enumerate(A0)if b&bit[i]]for i in range(256)])
u=np.asarray([x for j,x in anchor],np.int32)
phi=np.bitwise_or.reduce(u[G[:,F]],axis=2)
assert np.all(np.sort(phi,axis=1)==np.arange(256))
H=np.array([w.bit_count()for w in range(256)])
for i in range(8):assert (H[phi^phi[:,np.arange(256)^(1<<i)]]==1).all()
j=np.array([k for k,x in anchor])
assert (phi[:,:,None]&(255^(3<<(2*j[G[:,F]])))==u[G[:,F]]).all()
def upper(q,d):
 A=[[0,0]for _ in q];B=[[0,0]for _ in q];tie=[];tot=0
 for s in range(256):
  ds=[((anchor[i][1]^s)&(255^(3<<(2*anchor[i][0])))).bit_count()for i in q]
  dc=min(((s^x).bit_count()for x in d),default=9)
  dm=min(ds);tot+=min(dc,dm+1)
  if dc<=dm:continue
  g=[(i,((s^(s>>1))>>(2*anchor[q[i]][0]))&1)for i,f in enumerate(ds)if f==dm]
  if len(g)==1:
   a,b=g[0];A[a][b]+=1
  else:
   tie.append(g)
   for a,b in g:B[a][b]+=1
 ub=(512-tot)*unit;delta={}
 for i,((x,y),(r,q1))in enumerate(zip(A,B)):
  ub+=hi(x,y)
  if r:delta[i,0]=(hi(x+r,y)-lo(x,y)+r-1)//r
  if q1:delta[i,1]=(hi(x,y+q1)-lo(x,y)+q1-1)//q1
 ub+=sum(max(delta[pair]for pair in g)for g in tie)
 return ub
def verify(q,aa,st):
 k=len(q);left=16-2*k;cut=lim[k]
 a0=a2=0
 for i in q:a0|=A0[i];a2|=A2[i]
 def step(d,c0,c1,c2,pool):
  r=left-len(d)
  rep=28*k+9*len(d)-(aa|c1).bit_count()
  if r:
   values=sorted(((D1[i]&(aa|c1)).bit_count(),i)for i in pool)
   for pos in range(len(values)-r+1):
    if rep+sum(j[0]for j in values[pos:pos+r])>cut:break
    i=values[pos][1]
    step(d+[i],c0|bit[i],c1|D1[i],c2|D2[i],[h for _,h in values[pos+1:]])
   return
  st[1]+=1
  nd=9*left-(c0|(c1&~a0)).bit_count()
  nq=28*k-((a0&~c0)|(aa&~c1)).bit_count()
  assert nd+nq==rep
  past=256-(aa|c2).bit_count()
  deep=256-(a2|c2).bit_count()
  if nd*unit+omit(k,nq)+(past-deep)*(unit-hi(1,0))+deep*unit>extra(k):return
  st[2]+=1;up=upper(q,d);st[3]=max(st[3],up)
  if up>=goal:raise ValueError((q,d,up))
 step([],0,0,0,list(range(256)))
def main():
 print('Exact thresholds',lim,flush=True)
 current={(0,):A1[0]};out={}
 for k in range(2,9):
  limit=max(lim[j]for j in range(max(k,5),9))
  nxt={}
  for sel,m in current.items():
   for x in range(sel[-1]+1,256):
    union=m|A1[x]
    if 28*k-union.bit_count()<=limit and canonical(sel+(x,)):nxt[sel+(x,)]=union
  current=nxt;print(k,len(current),flush=True)
  if k<5:continue
  st=[0,0,0,0]
  for q,union in current.items():
   if 28*k-union.bit_count()<=lim[k]:
    st[0]+=1;verify(q,union,st)
  out[k]=st;print('integer',k,st,goal,flush=True)
  ref=json.loads(Path('mobile-0.826.json').read_text())['results'][str(k)]
  assert (st[0],st[1])==(ref['classes'],ref['leaves'])
 Path('integer.json').write_text(json.dumps(dict(p_numerator=413,p_denominator=500,scale=unit,goal=goal,thresholds=lim,
   cols=['classes','leaves','secants','max_secant_upper_in_scaled_units'],checks=out),indent=2)+'\n')
if __name__=='__main__':main()
