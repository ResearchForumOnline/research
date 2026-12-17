"""Tuna-9 target. The first element of an edge is logical bit a (least significant).
q_b q_a = 00,10,01,11 represent L,M,R,vac. Time in inverse link strengths."""
from pathlib import Path
import numpy as np
import json, math, hashlib, itertools
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator,Statevector
from scipy.linalg import expm
from cqasm.v3x import Analyzer
PI=math.pi
TAU=2/3*math.asin(.75)
PHI=math.asin(math.sqrt(2)/4)
AXES={'same20':(20,20),'same110':(110,110),'diff90':(20,110),'diff180':(20,-160)}
EDGES=[(0,1),(3,6),(8,7),(5,2)]
FIVE=PI/36
def rot(g,v,q):return (g,q,v)
def gate(g,q):return (g,q)
def cx(a,b):return [('H',b),('CZ',a,b),('H',b)]
def bright():
    # Ry(45) Z Ry(-45) = H, applied iff bit b is 0.
    return [rot('Ry',-PI/4,0),('CZ',1,0),('Z',0),rot('Ry',PI/4,0)]
def entries(k,axis=PHI):
    if k in AXES:
        first,second=np.deg2rad(AXES[k])
        before=entries('mid',axis=first)[4:-4]
        after=entries('mid',axis=second)[4:-4]
        return bright()+before+[('barrier',)]+after+bright()
    if k=='direct':
        # x(a), s(b), cy(b,a)
        return [('X',0),('S',1),('Sdag',0)]+cx(1,0)+[('S',0)]
    if k in ('pair','mid'):
        # exp(-i pi n.sigma / 2) on b for a=0. S on a supplies relative phase.
        block=[rot('Rz',-axis,1),('mY90',1),('CZ',0,1),('Z',1),('Y90',1),rot('Rz',axis,1),('S',0)]
        return bright()+block+([('barrier',)]+block if k=='pair' else [])+bright()
    if k in ('peak+','peak-'):
        # One interval of duration 2pi/3 gives exp(+/-2pi i/3) on bright and middle.
        return bright()+[rot('Rz',-2*PI/3 if k=='peak+' else 2*PI/3,0)]+bright()
    if k=='xonly':return [('X',0)]
    if k=='blank':return []
    signs={'wall':[1,-1,1,-1],'fixed+':[1]*4,'fixed-':[-1]*4,'ticks':[1,-1,1,-1],
           'one':[1],'two':[1,-1],'three':[1,-1,1]}[k]
    dt=36/64 if k=='ticks' else TAU
    ops=bright()+[('X',0)]
    for i,s in enumerate(signs):
        beta=math.acos(-s/3)
        if i:ops.append(('barrier',))
        ops += [rot('Ry',-beta,1),rot('Rz',1.5*dt,1)] +cx(0,1)+ [rot('Rz',-1.5*dt,1)]+cx(0,1)+[rot('Ry',beta,1),rot('Rz',-s*dt/2,0)]
    return ops+[('X',0)]+bright()
def physical(ops):
    return [(op[0],op[1],FIVE*round(op[2]/FIVE)) if op[0] in ('Ry','Rz') else op for op in ops]
def circuit(ops):
    c=QuantumCircuit(2)
    for g,*args in ops:
        if g=='CZ':c.cz(*args)
        elif g=='barrier':c.barrier()
        elif g in ('Rz','Ry'):getattr(c,g.lower())(args[1],args[0])
        elif g in ('mY90','Y90'):c.ry((-1 if g[0]=='m' else 1)*PI/2,args[0])
        else:getattr(c,{'Sdag':'sdg'}.get(g,g.lower()))(args[0])
    return c
def reference(k):
    if k in ('peak+','peak-'):signs=[1 if k=='peak+' else -1];dt=2*PI/3
    else:
        signs={'fixed+':[1]*4,'fixed-':[-1]*4,'wall':[1,-1]*2,'pair':[1,-1]*2,'direct':[1,-1]*2,
               'ticks':[1,-1]*2,'mid':[1,-1],'one':[1],'two':[1,-1],'three':[1,-1,1]}[k]
        dt=36/64 if k=='ticks' else TAU
    U=np.eye(4,dtype=complex)
    for s in signs:
        h=np.array([[0,0,1,0],[0,0,1,0],[1,1,s,0],[0,0,0,0]])
        U=expm(-1j*h*dt)@U
    return U
def err(u,v):
    z=np.vdot(v,u)
    return float(np.linalg.norm(u-v*z/abs(z),2))
def requested(k,state):
    ops=entries(k)
    if state=='z+':return ops
    if state=='z-':return [('X',0),('X',1),('barrier',)]+ops
    angle={'x+':0,'x-':PI,'y+':PI/2,'y-':-PI/2}[state]
    prep=[('H',1)]+cx(1,0)
    test=[('H',1)]
    # For peak+, the transfer amplitude is (-3+i sqrt(3))/4 relative to vacuum.
    # Correct the known -30 degree offset of the vacuum phase in the analyzer.
    correction=-PI/6 if k=='peak+' else (PI/6 if k=='peak-' else 0.)
    if angle:prep.append(rot('Rz',angle,1))
    if correction-angle:test.insert(0,rot('Rz',math.remainder(correction-angle,2*PI),1))
    return prep+[('barrier',)]+ops+[('barrier',)]+test
def verify():
    table={}
    for k in ('fixed+','fixed-','wall','pair','direct','ticks','peak+','peak-','mid','one','two','three'):
        v=reference(k)
        raw=Operator(circuit(entries(k))).data
        u=Operator(circuit(physical(entries(k)))).data
        assert err(raw,v)<1e-12,(k,raw,v)
        if k in ('pair','direct','peak+','peak-'):assert err(u,v)<1.e-12
        probs={}
        for s in ('z+','z-','x+','x-','y+','y-'):
            p=Statevector.from_instruction(circuit(physical(requested(k,s)))).probabilities()
            probs[s]=float(p[1 if s=='z+' else 3])
        table[k]=dict(CZ=circuit(entries(k)).count_ops()['cz'],unrounded_error=err(raw,v),rounded_error=err(u,v),
                      ideal_arrival=float(abs(v[1,0])**2),grid_probabilities=(abs(u[:,0])**2).tolist(),grid_state_tests=probs)
        print('%-7s %2d CZ    %.8f -> %.8f   grid error %.6f'%(k,table[k]['CZ'],abs(v[1,0])**2,probs['z+'],err(u,v)))
    for phi in np.linspace(-PI,PI,721):
        assert err(Operator(circuit(entries('pair',axis=phi))).data,reference('wall'))<1e-12
    for k in ('pair','direct'):
        assert min(table[k]['grid_state_tests'].values())>1-1e-12
    Path('ideal.json').write_text(json.dumps(table,indent=2)+'\n')
def qasm(arms,edges,state):
    body=['version 3.0','qubit[9] q','bit[9] b']
    for lane,(k,(a,b)) in enumerate(zip(arms,edges)):
        q=[f'q[{a}]',f'q[{b}]']
        for op in physical(requested(k,state[lane] if isinstance(state,list) else state)):
            g=op[0]
            if g=='barrier':body.append(f'barrier q[{min(a,b)},{max(a,b)}]')
            elif g=='CZ':body.append(f'CZ {q[op[1]]}, {q[op[2]]}')
            elif g in ('Ry','Rz'):body.append(f'{g}({op[2]:.15f}) {q[op[1]]}')
            else:body.append(f'{g} {q[op[1]]}')
    body.extend(['barrier q','b = measure q'])
    return '\n'.join(body)+'\n'
def build(design):
    manifest={}
    for label,arms,edges,state,shots in design:
        assert len(arms)==len(edges)==4 and len(set(itertools.chain(*edges)))==8
        text=qasm(arms,edges,state)
        checked=Analyzer().analyze_string(text)
        assert not isinstance(checked,list),checked
        raw=text.encode('ascii')
        file=Path('circuits',label+'.cq')
        if file.exists():assert file.read_bytes()==raw
        else:file.write_bytes(raw)
        manifest[label]=dict(arms=arms,edges=edges,state=state,shots=shots,sha256=hashlib.sha256(raw).hexdigest())
    path=Path('manifest.json')
    if path.exists():
        old=json.loads(path.read_text())
        for k in old: assert k not in manifest or old[k]==json.loads(json.dumps(manifest[k]))
        manifest={**old,**manifest}
    path.write_text(json.dumps(manifest,indent=2)+'\n')
def latin(prefix,items,edges,state='z+',shots=4096):
    # Cyclic Latin square with reordered columns. Every arm occurs once at each site.
    return [(prefix+str(k),[items[(i+k)%4] for i in (0,1,3,2)],edges,state,shots) for k in range(4)]
if __name__=='__main__':
    verify()
    build(latin('a',['wall','direct','pair','fixed+'],EDGES)+
          latin('b',['pair','fixed-','wall','direct'],[(b,a) for a,b in EDGES]))
