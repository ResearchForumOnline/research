"""Recover degree-one stages from paraunitary polynomials without the generating gates."""
from core import report
import numpy as np

def stage(P,B):
    C=np.zeros((len(B)+1,*P.shape),complex)
    C[:-1]=B-P@B
    C[1:]+=P@B
    return C

def strip(A,tol):
    proj=[];C=A.copy()
    while len(C)>1:
        u,s,_=np.linalg.svd(C[-1])
        V=u[:,s>tol]
        P=V@V.conj().T
        proj.append(P)
        C=C[:-1]+P@(C[1:]-C[:-1])
    v=C[0]
    for p in reversed(proj):C=stage(p,C)
    return C,v,proj

def run():
    r=np.random.default_rng(723)
    err=unit=0
    ntest=0
    for n in [2,3,4,5]:
        def U():return np.linalg.qr(r.normal(size=(n,n))+1j*r.normal(size=(n,n)))[0]
        for d in range(1,7):
            for _ in range(20):
                B=U()[None,:,:]
                for i in range(d):
                    v=U()[:,:1]
                    B=stage(v@v.conj().T,B)
                C,Q,P=strip(B,1e-9)
                diff=np.max(abs(C-B));u=np.max(abs(Q.conj().T@Q-np.eye(n)))
                err=max(err,diff);unit=max(unit,u)
                ntest+=1
    # Orthogonal projectors give cancellation of the nominal top degree.
    I=np.eye(2)
    e=np.diag([0.,1.])
    A=stage(e,stage(I-e,I[None,:,:]))
    assert np.array_equal(A[1],I) and not np.any(A[[0,2]])
    # Same measured counts, different unrecorded interference.
    H=np.array([[1.,1.],[1.,-1.]])/np.sqrt(2)
    B=H@stage(e,H[None,:,:])
    assert np.allclose(B.sum(0),I)
    assert np.allclose(B[0]-B[1],I[::-1])
    assert err<1e-7 and unit<1e-7
    report('synthesis',trials=ntest,recovery=float(err),unitary=float(unit))
if __name__=='__main__':run()

