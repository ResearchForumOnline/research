"""Binary barrier control. Units J=1 and hbar=1. No backend, device or account is used."""
from itertools import product
from math import asin,cos,sin,acos,sqrt,pi
import numpy as np
from core import OUT, ROOT, save, report

DT=2*asin(3/4)/3
PLAN=[1,-1,1,-1]
G=np.array([[0,1,0],[1,0,1],[0,1,0]],float)
D=np.diag([0.,1.,0.])
def evolve(H,t):
    w,v=np.linalg.eigh(H)
    return (v*np.exp(-1j*t*w))@v.conj().T

def line(seq,t=DT,zero=0.,left=1.,right=1.,scale=1.):
    B=np.array([[0,left,0],[left,0,right],[0,right,0]],float)
    U=np.eye(3,dtype=complex)
    for b in seq: U=evolve(B+(b*scale+zero)*D,t)@U
    return U

def compact(b,t):
    x=1.5*t
    return np.exp(-1j*b*t/2)*(np.eye(2)*cos(x)-1j*sin(x)*np.array([[-b,2*sqrt(2)],[2*sqrt(2),b]])/3)
def split(seq,t,n):
    # Symmetric splitting in the three-site basis, with no sign-dependent eigensolve.
    U=np.eye(3,dtype=complex)
    A=evolve(G,t/(2*n))
    for b in seq:
        Z=np.diag([1.,np.exp(-1j*b*t/n),1.])
        U=np.linalg.matrix_power(A@Z@A,n)@U
    return U

def prob(U):return float(abs(U[2,0])**2)
def avg(U):
    # Average input-state fidelity of a qubit routed with fixed -1 phase correction.
    a=-U[2,0]
    return float(.5+a.real/3+abs(a)**2/6)
def circuit(seq,t):
    change=['x q[1];','ry(-pi/4) q[0];','h q[0];','cx q[1],q[0];','h q[0];','ry(pi/4) q[0];','x q[1];']
    lines=['OPENQASM 2.0;','include "qelib1.inc";','qreg q[2];','creg c[2];',
           '// q[1]q[0]: 00 left, 10 middle, 01 right, 11 unused.',
           *change,'x q[0];']
    for b in seq:
        beta=acos(-b/3)
        lines.extend([f'// signed detuning {b:+d}',f'ry({-beta:.17f}) q[1];',
          f'rz({1.5*t:.17f}) q[1];','cx q[0],q[1];',f'rz({-1.5*t:.17f}) q[1];','cx q[0],q[1];',
          f'ry({beta:.17f}) q[1];',f'u1({-b*t/2:.17f}) q[0];','barrier q;'])
    return '\n'.join(lines+['x q[0];',*change,'measure q -> c;',''])

def emit():
    out=ROOT/'circuits'
    out.mkdir(exist_ok=True)
    for label,seq,t in [('switch',PLAN,DT),('fixed',[1]*4,DT),('ticks',PLAN,36/64)]:
        (out/(label+'.qasm')).write_text(circuit(seq,t),encoding='ascii',newline='\n')
    # 1-bit sign (1 = +), seven unsigned duration bits. Units 1/(64J).
    code=bytes([(int(b>0)<<7)|36 for b in PLAN])
    (out/'control.bin').write_bytes(code)
    (out/'control.txt').write_text('\n'.join(format(b,'08b') for b in code)+'\n',encoding='ascii',newline='\n')

def run():
    ideal=line(PLAN)
    goal=np.array([[0,0,-1],[0,-1,0],[-1,0,0]])
    assert np.max(abs(ideal-goal))<1e-12
    assert np.max(abs(compact(-1,DT)@compact(1,DT)@compact(-1,DT)@compact(1,DT)+np.eye(2)))<1e-12
    for t in np.linspace(0,2*pi,361):
        expected=(1-cos(t))**2*(4*cos(t)+5)/9
        assert abs(prob(line([1],t))-expected)<1e-12 and abs(expected-prob(line([-1],t)))<1e-12
    # Pulse budget. Every bit word under uniform 1/8 time ticks, including nonalternating signs.
    sweep=[]
    V=np.array([1.,0.],complex)[:,None]
    for m in range(1,20):
        V=np.concatenate([compact(s,1/8)@V for s in (-1,1)],axis=1)
        p=np.abs((V[0]-1)/2)**2
        k=int(np.argmax(p))
        word=format(k,'0'+str(m)+'b')[::-1]
        direct=line([1 if b=='1' else -1 for b in word],1/8)
        assert abs(prob(direct)-p[k])<1e-12
        sweep.append(dict(ticks=m,count=2**m,best=word,peak=float(p[k]),over99=int(sum(p>=.99)),
                          over999=int(sum(p>=.999)),mean=float(np.mean(p))))
    save('words',sweep)
    # Deterministic grid of branch mismatch, common detuning offset, gain and duration error.
    rows=[]
    for dl,dr,offset,dg,dt in product([-.05,0.,.05],repeat=5):
        args=dict(left=1+dl,right=1+dr,zero=offset,scale=1+dg,t=DT*(1+dt))
        u=line(PLAN,**args)
        ctrl=max(prob(line([s]*4,**args)) for s in [-1,1])
        op=line([0]*4,**{**args,'t':pi/(4*sqrt(2))*(1+dt)})
        rows.append(dict(left=dl,right=dr,offset=offset,gain=dg,time=dt,p=prob(u),
                         avg_fidelity=avg(u),fixed=ctrl,open=prob(op)))
    save('wall_grid',rows)
    # Dynamical dephasing. After each block attenuate all site off-diagonals by exp(-gamma*t).
    def noisy(seq,t,gamma):
        rho=np.diag([1.,0.,0.])
        for s in seq:
            U=evolve(G+s*D,t)
            rho=U@rho@U.conj().T
            keep=np.exp(-gamma*t)
            rho=rho*keep+np.diag(np.diag(rho))*(1-keep)
        return float(rho[2,2].real)
    noise=[dict(gamma=g,switch=noisy(PLAN,DT,g),fixed=noisy([1]*4,DT,g),
                open=noisy([0]*4,pi/(4*sqrt(2)),g)) for g in [0,.01,.05,.1,.25,.5,1,2,5,10]]
    save('wall_noise',noise)
    alt=[]
    for n in [1,2,4,8,16,32]:
        S=split(PLAN,DT,n)
        alt.append(dict(n=n,p=prob(S),error=float(np.linalg.norm(S-goal,2))))
    save('split',alt)
    raw=(ROOT/'circuits'/'control.bin').read_bytes()
    assert len(raw)==4 and all((b&127)==36 for b in raw)
    ticks=line([1 if b&128 else -1 for b in raw],36/64)
    assert [int(b,2) for b in (ROOT/'circuits'/'control.txt').read_text().split()]==list(raw)
    for name,seq,t in [('switch',PLAN,DT),('fixed',[1]*4,DT),('ticks',PLAN,36/64)]:
        assert (ROOT/'circuits'/(name+'.qasm')).read_text()==circuit(seq,t)
    report('wall_summary',slot=DT,T=4*DT,open_T=pi/sqrt(2),fixed=prob(line([1]*4)),
           switch=prob(ideal),floor=min(r['p'] for r in rows),floor_avg=min(r['avg_fidelity'] for r in rows),
           median=float(np.median([r['p'] for r in rows])),at99=sum(r['p']>=.99 for r in rows),
           better_fixed=sum(r['p']>r['fixed'] for r in rows),better_open=sum(r['p']>r['open'] for r in rows),
           binary=prob(ticks),binary_avg=avg(ticks),words=sum(r['count'] for r in sweep))
if __name__=='__main__':
    import sys
    if '--emit' in sys.argv:emit()
    run()

