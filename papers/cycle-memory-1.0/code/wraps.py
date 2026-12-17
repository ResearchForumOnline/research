"""Classical part. All checks use integers or exact fractions."""
from itertools import combinations,product
from random import Random
from fractions import Fraction as F
from statistics import mean
from core import report,save

def pack(p,m):
    z=[[0,0,0] for _ in range(m)]
    for k,x in enumerate(p):
        j,r=divmod(k,m)
        for i,c in enumerate([1,j,j*j]): z[r][i]+=x*c
    return z

def mul(x,y):
    m=len(x)
    z=[[0,0,0] for _ in x]
    for r,(a,b,c) in enumerate(x):
        for s,(d,e,f) in enumerate(y):
            h,t=divmod(r+s,m)
            z[t][0]+=a*d
            z[t][1]+=b*d+a*e+h*a*d
            z[t][2]+=c*d+2*b*e+a*f+2*h*(b*d+a*e)+h*h*a*d
    return z

def bounds(a,b,c,J):
    if b==0: return F(0),F(0)
    k=c//b
    return F((2*k+1)*b-c,k*(k+1)),min(F(a),F((J+1)*b-c,J))

def extreme(a,b,c,J):
    # Enumerate all basic feasible solutions by Lagrange interpolation.
    if J==1: return b,b
    vals=[]
    for xyz in combinations(range(J+1),3):
        w=[]
        for k in xyz:
            i,j=[z for z in xyz if z!=k]
            w.append(F(c-(i+j)*b+i*j*a,(k-i)*(k-j)))
        if min(w)>=0: vals.append(sum(v for k,v in zip(xyz,w) if k))
    return min(vals),max(vals)

def chain(n,edges,m):
    # Direct polynomial recursion and independently updated quotient moments.
    p=[[1],[0],[0]]
    z=[pack(t,m) for t in p]
    for _ in range(n):
        P=[[0]*(len(p[0])+1) for _ in p]
        Z=[[[0]*3 for _ in range(m)] for _ in p]
        for i,j,b,w in edges:
            for k,c in enumerate(p[i]): P[j][k+b]+=c*w
            for r,(a,d,f) in enumerate(z[i]):
                h,t=divmod(r+b,m)
                for l,c in enumerate((a,d+h*a,f+2*h*d+h*a)): Z[j][t][l]+=w*c
        p,z=P,Z
        assert z==[pack(row,m) for row in p]
    return [sum(x) for x in zip(*p)]

def run():
    nv=0
    for J in range(1,8):
        for cts in product(range(3),repeat=J+1):
            t=tuple(pack(cts,1)[0])
            assert bounds(*t,J)==extreme(*t,J)
            nv+=1
    ng=0
    for seed in [314159,271828]:
        rng=Random(seed)
        for _ in range(1000):
            m=rng.randrange(1,10)
            x,y,zz=([rng.randrange(21) for i in range(rng.randrange(1,23))] for j in range(3))
            p=[0]*(len(x)+len(y)-1)
            for i,a in enumerate(x):
                for j,b in enumerate(y): p[i+j]+=a*b
            X,Y,Z=[pack(t,m) for t in (x,y,zz)]
            assert mul(X,Y)==pack(p,m)
            assert mul(mul(X,Y),Z)==mul(X,mul(Y,Z))
            ng+=1
    rows=[]
    for seed in [1279,1301]:
        rng=Random(seed)
        for kind,n,m,rep in product(['ring','marked'],[12,24,48,96],[2,3,5,7],range(12)):
            if kind=='ring':
                E=[]
                for i in range(3):
                    w=rng.randrange(1,10)
                    E.extend([(i,i,0,10-w),(i,(i+1)%3,int(i==2),w)])
                limit=n//3
            else:
                E=[]
                for i in range(3):
                    a,b=sorted(rng.sample(range(1,10),2))
                    for j,w in enumerate([a,b-a,10-b]):
                        E.append((i,j,rng.randrange(2),w))
                limit=n
            p=chain(n,E,m)
            den=sum(p)
            assert den==10**n and sum(p[limit+1:])==0
            z=pack(p,m)
            truth=F(sum(p[m:]),den)
            L=U=C=F(0)
            for r,(a,b,c) in enumerate(z):
                l,u=bounds(a,b,c,max(0,(limit-r)//m))
                C+=F(b*b,c) if c else 0
                L+=l
                U+=u
            l,u=bounds(*[sum(x) for x in zip(*z)],limit//m)
            assert l<=L<=truth*den<=U<=u and C<=L
            rows.append(dict(seed=seed,kind=kind,n=n,m=m,rep=rep,prob=float(truth),
                         low=float(L/den),high=float(U/den),sharp=float((U-L)/den),
                         pooled=float((u-l)/den),cauchy=float((U-C)/den),
                         vs_pool=int(U-L<u-l),vs_cs=int(L>C),point=int(U==L)))
    save('wraps',rows)
    def stats(r):
        return [len(r)]+[sum(x[k] for x in r) for k in ['vs_pool','vs_cs','point']]+[round(mean(x[k] for x in r),8) for k in ['pooled','cauchy','sharp']]
    report('wrap_summary',vertices=nv,products=ng,steps=sum(x['n'] for x in rows),
           all=stats(rows),ring=stats([x for x in rows if x['kind']=='ring']),
           marked=stats([x for x in rows if x['kind']=='marked']),stress=stats([x for x in rows if x['seed']==1301]))
if __name__=='__main__':run()

