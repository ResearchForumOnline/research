"""Four-moment Gaussian tail bounds in decimal arithmetic."""
from decimal import Decimal as D, getcontext
from itertools import product
from core import report,save

def quadrature(m,L):
    a,b,c,d=m
    if not a: return D(0),D(0)
    h=a*c-b*b
    if h==0:
        # Only called on nondegenerate cases or a known point mass.
        assert abs(d/a-(b/a)**3)<D('1e-60')
        return (a*(-b/a).exp(),)*2
    assert h>0 and L*b>c
    s=(a*d-b*c)/h
    p=(b*d-c*c)/h
    delta=(s*s-4*p).sqrt()
    x,y=(s-delta)/2,(s+delta)/2
    u=(a*y-b)/(y-x)
    z=(L*c-d)/(L*b-c)
    v=(L*b-c)/(z*(L-z))
    w=(c-z*b)/(L*(L-z))
    assert 0<=x<y<=L and 0<z<L and min(v,w,a-v-w,u,a-u)>=-D('1e-60')
    def moment(nodes,i):
        return sum(t*(x**i if i else 1) for x,t in nodes)
    rules=[[(x,u),(y,a-u)],[(D(0),a-v-w),(z,v),(L,w)]]
    for r in rules:
        for i in range(4):assert abs(moment(r,i)-m[i])<D('1e-60')*max(1,L**i)
    return tuple(sum(t*(-x).exp() for x,t in r) for r in rules)

def check(g,r,t,h):
    # t = a*x^2. The scale variable is t times the product of squared branch contractions.
    m=[]
    for j in range(4):
        a=sum(w*v**(2*j) for w,v in zip(g,r))
        m.append(t**j * (a**h if h else 1)/(1-a))
    L=t*max(r)**(2*h)
    lo,hi=quadrature(m,L)
    # Independently sum 32 exact depths then use Taylor degrees 5 and 6 for the rest.
    # Binomial multiplicities are valid because scalar dilations commute.
    from math import comb
    direct=D(0)
    for n in range(h,h+32):
        for k in range(n+1):
            z=t*r[0]**(2*k)*r[1]**(2*(n-k))
            direct+=comb(n,k)*g[0]**k*g[1]**(n-k)*(-z).exp()
    from math import factorial
    rest=[]
    for j in range(7):
        ratio=g[0]*r[0]**(2*j)+g[1]*r[1]**(2*j)
        rest.append((-t)**j*ratio**(h+32)/(1-ratio)/factorial(j))
    dl=direct+sum(rest[:-1])
    dh=direct+sum(rest)
    a,b,c,d=m
    tay=a-b+c/2-d/6
    tu=tay+d*L/24
    # Degree-three interpolant at the roots of T4 mapped to [0,L].
    roots=[L*(1+i*(2+j*D(2).sqrt()).sqrt()/2)/2 for i,j in product([-1,1],repeat=2)]
    ch=D(0)
    for x in roots:
        i,j,k=[y for y in roots if y!=x]
        ch+=(-x).exp()*(d-(i+j+k)*c+(i*j+j*k+i*k)*b-i*j*k*a)/((x-i)*(x-j)*(x-k))
    er=a*L**4/3072
    # Intersect generic enclosures with the support range, for both baselines.
    tl,tu=max(tay,a*(-L).exp()),min(tu,a,a-b+c/2)
    cl,cu=max(ch-er,a*(-L).exp()), min(ch+er,a)
    tol=D('1e-55')
    assert tl-tol<=lo<=hi+tol and hi<=tu+tol
    assert cl-tol<=lo and hi<=cu+tol
    assert dl>=lo-tol and dh<=hi+tol, (dl-lo,hi-dh)
    a4=sum(w*v**8 for w,v in zip(g,r))
    tu5=min(tu,tay+t**4*a4**h/(24*(1-a4)))
    assert dl>=tl-tol and dh<=tu5+tol
    return dict(taylor5=float(tu5-tl),lo=float(lo),hi=float(hi),width=float(hi-lo),taylor=float(tu-tl),
                cheb=float(cu-cl),refwidth=float(dh-dl),ref=float((dh+dl)/2),
                miderr=float(abs(hi+lo-dh-dl)/2))
def run():
    from statistics import median
    getcontext().prec=86
    rows=[]
    for G,f,r,s,t,h in product(['.5','.85','.97'],['.25','.5'],['.2','.5'],['.6','.8'],['.25','1','4','16','64'],[0,2,5]):
        g=(D(G)*D(f),D(G)*(1-D(f)))
        rows.append(dict(G=G,f=f,r=r,s=s,t=t,h=h,**check(g,(D(r),D(s)),D(t),h)))
    save('gaussian',rows)
    # Exact degeneration at scale 1, and a signed counterexample.
    assert quadrature([D(2)]*4,D(1))==(2*(-D(1)).exp(),)*2
    assert D(1)/(1+D('.5')*D('.25')) > D(1)/(1+D('.5'))
    def stat(rs):
        return [len(rs),sum(x['width']<x['taylor'] for x in rs),sum(x['width']<x['cheb'] for x in rs),
                median(x['taylor']/x['width'] for x in rs),median(x['cheb']/x['width'] for x in rs),
                max(x['refwidth'] for x in rs),sum(x['width']<x['taylor5'] for x in rs),median(x['taylor5']/x['width'] for x in rs)]
    report('gaussian_summary',all=stat(rows),**{'h'+str(h):stat([r for r in rows if r['h']==h]) for h in [0,2,5]})
if __name__=='__main__':run()

