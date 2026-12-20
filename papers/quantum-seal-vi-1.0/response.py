"""Exploratory one-way search. One local binary setting and outcome at each site.
Finite simultaneous best responses, not a proof of global optimality. No hardware.
"""
import numpy as np,csv,json,sys,itertools
from pathlib import Path
def bit(i,n):return np.array(i)[...,None]>>np.arange(n)&1
z=np.arange(256);y=np.arange(16);S=bit(z,8);Y=bit(y,4)
r=np.arange(4);T=1.-2*S[:,2*r+Y];W=T.reshape(256,64)/16
q=np.array([0,140,180,56]);d=np.array([232,227,111,100,86,93,209,218])
classic=np.array([sum(((((i&j).bit_count()&1)^b)<<j)for j in range(8))for i in range(8)for b in (0,1)])
def cells(arm='b',blocks=range(6)):
 V=np.zeros((4,4))
 for row in csv.DictReader(open('prior.csv')):
  if row['arm']==arm and int(row['block']) in blocks:
   V[int(row['cell'])]+=np.array([int(row['n'+m])for m in ('00','01','10','11')])
 return V.reshape(2,2,2,2)/V.sum(1).reshape(2,2,1,1)
def project(M):
 # Orthogonal projection of moments. Remove the two remote marginal dependencies on each side.
 s=np.array([1.,-1.])
 A=np.einsum('xyab,a->xy',M,s).mean(1);B=np.einsum('xyab,b->xy',M,s).mean(0)
 E=np.einsum('xyab,a,b->xy',M,s,s)
 V=(1+np.einsum('x,a->xa',A,s)[:,None,:,None]+np.einsum('y,b->yb',B,s)[None,:,None,:]+np.einsum('xy,a,b->xyab',E,s,s))/4
 assert V.min()>=0 and abs(V.sum((2,3))-1).max()<1e-10
 assert np.allclose(V.sum(3)[:,0],V.sum(3)[:,1])and np.allclose(V.sum(2)[0],V.sum(2)[1])
 return V
def pwin(M):return float(.25*sum(M[x,k,a,a^(x*k)]for x,k,a in itertools.product(range(2),repeat=3)))
def score(p):return (95+14*p)/128
def symmetric(p):
 return np.array([[[[(p if a^b==x*k else 1-p)/2 for b in (0,1)]for a in (0,1)]for k in (0,1)]for x in (0,1)])
def decoder(kind,rng):
 # seed a mix of quantum and direct messages. The optimization can break any pairing.
 loc=np.zeros(16,int);axis=np.arange(16)%2
 if kind in [0,1]:
  book=np.r_[np.repeat(q,2),d] if not kind else np.repeat([0,21,38,51,56,45,30,11],2)*4
  paired=8 if not kind else 16
 elif kind==2:book=classic;paired=0
 else:
  paired=int(rng.integers(17));book=rng.choice(z,size=16,replace=False);loc=rng.integers(4,size=16)
 if kind<3 and rng.random()<.7:
  q0=[0,1]+list(rng.permutation(np.arange(2,8)));book=bit(book,8)[:,q0]@(1<<np.arange(8))
 F=Y[:,loc].T.copy();R=(1.-2*bit(book,8)[:,2*r+Y])[:,:,None,:].repeat(2,axis=2)
 for m in range(paired):R[m,:,:,loc[m]]=(1.-2*axis[m])*np.array([1.,-1.])
 return F,R
def mutate(F,R,rng):
 f=F.copy();a=R.copy()
 for m in rng.choice(y,int(rng.integers(1,6)),replace=False):
  u=int(rng.integers(6));j=rng.integers(4);i=rng.integers(2)
  if u==0:a[m]*=-1
  if u==1:a[m,Y[:,j]==i,:,j]*=-1
  if u==2:a[m]=1-2*bit(rng.integers(256),8)[2*r+Y][:,None,:]
  if u==3:f[m]=Y[:,j];a[m,:,:,j]=(-1)**int(i)*np.array([1.,-1.])
  if u==4:
   k=rng.integers(16);f[m,k]^=1;a[m,k]=rng.choice([-1.,1.],size=(2,4))
  if u==5:f[m]^=1;a[m,:,1]*=-1
 return f,a
def alice(M,F,R):
 # For x,a,m get the expected contribution for all selector patterns, then maximize
 # over m separately for each a. Alice's lookup table never receives the selector.
 B=np.einsum('xmuab,mubj->xamuj',M[:,F],R)
 v=(W@B.reshape(64,64).T).reshape(256,2,2,16)
 msg=v.argmax(-1);best=v.max(-1).sum(-1);a=best.argmax(1)
 return .5+best[z,a].mean()/8,a,msg[z,a]
def bob(M,x,m,F,R):
 # For each message, y-vector and setting, choose the best four signs at each outcome.
 weights=np.zeros((2,2,16,64))
 for a in (0,1):
  # Compress equal (x,a,m) rows without exposing source words.
  idx=x*16+m[:,a]
  weights[:,a]=(np.eye(32)[idx].T@W).reshape(2,16,64)
 v=np.einsum('xamuj,xkab->kmubj',weights.reshape(2,2,16,16,4),M)
 h=np.abs(v).sum((3,4))
 g=np.where(abs(h[0]-h[1])<1e-11,F,h.argmax(0))
 yy=v[g,y[:,None],y[None,:]]
 return g,np.where(np.abs(yy)<1e-11,R,np.sign(yy))
def value(M,x,m,F,R):
 out=0.
 for a,b in itertools.product(range(2),repeat=2):
  u=m[:,a];res=M[x[:,None],F[u],a,b]
  out+=np.sum(res*(T*R[u,:,b,:]).sum(2))
 return .5+out/(8*256*16)
def optimize(M,F,R):
 prev=-1
 for i in range(24):
  val,x,m=alice(M,F,R)
  assert val>=prev-1e-10,(val,prev)
  if val<prev+1e-11 or i==23:break
  prev=val;F,R=bob(M,x,m,F,R)
 return val,x,m,F,R,i+1
def main(n):
 rng=np.random.default_rng(206407)
 train=project(cells(blocks=[0,1,2]));test=project(cells(blocks=[3,4,5]))
 allp=pwin(cells());base=symmetric(allp)
 report={};rows=[]
 for label,M,U in [('balanced',base,base),('early',train,test),('late',test,train),('full',project(cells()),base)]:
  best=-1;iterations=0
  for start in range(n):
   F,R=decoder(start%4,rng);current=-1
   for step in range(10):
    f,a=(F,R) if step==0 else mutate(F,R,rng)
    v,x,m,g,h,t=optimize(M,f,a);iterations+=t
    if v>=current-1e-12 or rng.random()<.06:current=v;F=g;R=h
    if v>best+1e-12:
     best=v;best_rule=(x,m,g,h)
     assert np.isclose(value(M,*best_rule),v,rtol=0,atol=1e-11)
    rows.append([label,start,step,v,t])
   if start%100==0:print(label,start,best,flush=True)
  v=value(U,*best_rule)
  info=dict(training_parity=pwin(M),best=best,reference=score(pwin(M)),test=v,test_reference=score(pwin(U)),trials=n*10,iterations=iterations)
  assert best>=info['reference']-1e-10
  report[label]=info;print(label,info,flush=True)
  x,m,f,r=best_rule
  assert x.shape==(256,)and m.shape==(256,2)and m.max()<16 and f.shape==(16,16)and r.shape==(16,16,2,4)
  np.savez('rule-'+label+'.npz',x=x,m=m,y=f,response=r)
 with open('search.csv','w',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['model','start','mutation','rate','steps']);w.writerows(rows)
 Path('search.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 240)
