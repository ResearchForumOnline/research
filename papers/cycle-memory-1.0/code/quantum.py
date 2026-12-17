"""Finite path-amplitude, record-erasure and phase design checks."""
from itertools import combinations,product
from core import save,report
import numpy as np

def histories():
    rng=np.random.default_rng(1327)
    err=np.zeros(5)
    ntest=0
    for n in range(2,10):
        for rep in range(25):
            U=[np.linalg.qr(rng.normal(size=(3,3))+1j*rng.normal(size=(3,3)))[0] for j in range(n)]
            state=np.eye(3,dtype=complex)[:,0]
            T=np.zeros((n+1,3),complex)
            T[0]=state
            rho=np.outer(state,state)
            z=np.exp(2j*np.pi*rng.random())
            direct=state.copy()
            mask=np.array([0,0,1])
            for u in U:
                T=T@u.T
                T[:,2]=np.roll(T[:,2],1)
                rho=u@rho@u.conj().T
                rho[2,:2]=0
                rho[:2,2]=0
                direct=(u@direct)*[1,1,z]
            amp=z**np.arange(n+1)@T
            # Independently enumerate all 3^n phase paths, including zero amplitudes.
            B=np.zeros_like(T)
            for path in product(range(3),repeat=n):
                a=1; old=0
                for u,i in zip(U,path): a*=u[i,old];old=i
                B[path.count(2),path[-1]]+=a
            F=np.fft.fft(T,axis=0)
            no_read=T.T@T.conj()
            # Removing the counter coherently differs from forgetting its answer.
            anc=np.kron(state,np.eye(n+1)[:,0])
            for u in U:
                v=(u@anc.reshape(3,n+1))
                v[2]=np.roll(v[2],1)
                anc=v.ravel()
            W=anc.reshape(3,n+1)
            err=np.maximum(err,[abs(T-B).max(),abs(amp-direct).max(),
                    abs(no_read-F.T@F.conj()/(n+1)).max(),abs(no_read-W@W.conj().T).max(),abs(np.trace(no_read)-1)])
            assert abs(np.trace(rho)-1)<1e-12
            ntest+=1
    # Double Hadamard. Mark the |1> branch after each of two H gates.
    # Three H gates, mark after first two. Paths 01 and 10 have same count.
    H=np.array([[1,1],[1,-1]])/np.sqrt(2)
    T=np.zeros((3,2));T[0,0]=1
    for j in range(2):
        T=T@H.T
        T[:,1]=np.roll(T[:,1],1)
    T=T@H.T
    bucket=float(np.sum(T[:,0]**2))
    assert np.isclose(bucket,.75)
    assert max(err)<1e-11
    return dict(trials=ntest,paths=25*sum(3**n for n in range(2,10)),max_errors=err.tolist(),bucket=bucket)

pairs=list(combinations(range(3),2))
def X(ph):
    cols=[np.ones(len(ph))]
    for i,j in pairs:
        x=ph[:,j]-ph[:,i]
        cols.extend([np.sqrt(2)*np.cos(x),-np.sqrt(2)*np.sin(x)])
    return np.array(cols).T

def beta(r):
    return np.array([np.trace(r).real/3]+[a*np.sqrt(2)/3 for i,j in pairs for a in (r[i,j].real,r[i,j].imag)])
def design():
    rng=np.random.default_rng(11479)
    p=lambda n,b: 2*np.pi*np.outer(np.arange(n),[0,1,b])/n
    grid=2*np.pi*np.array([[0,i,j] for i,j in product(range(3),repeat=2)])/3
    settings={'linear8':p(8,2),'cyclic7':p(7,3),'cyclic8':p(8,3),'cyclic9':p(9,3),
              'grid9':grid,'grid8':grid[:-1]}
    def score(P):
        M=X(P)
        n=len(M)
        def loss(A):
            s=np.linalg.svd(A,compute_uv=False)
            return sum(1/s**2) if len(s)==7 and s[-1]>1e-10 else np.inf
        return [int(np.linalg.matrix_rank(M,tol=1e-10)),loss(M),max(loss(np.delete(M,i,axis=0)) for i in range(n)),
                max(loss(np.delete(M,[i,j],axis=0)) for i,j in combinations(range(n),2))]
    scores={k:score(P) for k,P in settings.items()}
    rand=[rng.uniform(0,2*np.pi,(8,3)) for _ in range(1000)]
    rr=np.array([score(P) for P in rand])
    assert np.isclose(scores['cyclic8'][2],1.75) and np.isfinite(scores['cyclic9'][3])
    assert np.isinf(scores['grid9'][3]) or scores['grid9'][3]>=scores['cyclic9'][3]-1e-9
    rows=[]
    for j in range(500):
        R=rng.normal(size=(3,3))+1j*rng.normal(size=(3,3))
        r=R@R.conj().T
        r*=rng.uniform(.55,1)/np.trace(r).real
        b=beta(r)
        for label,P in list(settings.items())+[('random8',rand[j])]:
            M=X(P)
            for sigma in (0,.03):
                Q=P+rng.normal(size=P.shape)*sigma
                v=np.exp(1j*Q)
                y=(np.sum(v.conj()*(v@r.T),axis=1)/3).real
                assert min(y)>=0 and max(y)<=1 and np.max(abs(y-X(Q)@b))<1e-12
                shots=5040//len(M)
                obs=rng.binomial(shots,y)/shots
                for missing in ([0,1] if len(M)==8 else [0]):
                    A=M[missing:]; obs1=obs[missing:]
                    est=np.linalg.lstsq(A,obs1,rcond=1e-11)[0]
                    rows.append(dict(case=j,scheme=label,phase_sd=sigma,lost=missing,
                            loss=float(np.sum((est-b)**2)),bias2=float(np.sum((np.linalg.pinv(A)@y[missing:]-b)**2))))
    save('phase',rows)
    def finite(z):return ['singular' if not np.isfinite(v) else round(float(v),7) for v in z]
    means={}
    for k in list(settings)+['random8']:
        means[k]=[round(float(np.median([x['loss'] for x in rows if x['scheme']==k and x['lost']==b and x['phase_sd']==s])),9)
                 for s,b in [(0,0),(.03,0),(0,1),(.03,1)] if b==0 or k.endswith('8')]
    report('quantum_summary',history=histories(),info={k:finite(v) for k,v in scores.items()},
           random_median=finite(np.median(rr,axis=0)),random_min=finite(np.min(rr,axis=0)),medians=means)
if __name__=='__main__':design()

