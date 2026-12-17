"""Optional second SDK verification, including complex phase and every column."""
import qiskit
from qiskit import qasm2,transpile
from qiskit.quantum_info import Operator,Statevector
import numpy as np
from wall import PLAN,DT,line
from core import ROOT,report

def check():
    raw={}
    for label,seq,t in [('switch',PLAN,DT),('fixed',[1]*4,DT),('ticks',PLAN,36/64)]:
        source=ROOT/'circuits'/(label+'.qasm')
        C=qasm2.loads(source.read_text(encoding='ascii')).remove_final_measurements(inplace=False)
        # Standard basis is 00 L, 01 R, 10 M, 11 spare.
        V=np.eye(4,dtype=complex)
        idx=[0,2,1]
        V[np.ix_(idx,idx)]=line(seq,t)
        U=Operator(C).data
        d=float(np.max(abs(U-V)))
        assert d<1e-11
        T=transpile(C,basis_gates=['rz','sx','x','cx'],optimization_level=1,seed_transpiler=73)
        assert np.max(abs(Operator(T).data-V))<1e-10
        s=Statevector.from_instruction(C)
        s.seed(7654)
        counts={str(k):int(v) for k,v in s.sample_counts(8192).items()}
        raw[label]=dict(matrix_error=d,rt=float(s.probabilities()[1]),simulated_counts=counts,
                        cx=int(T.count_ops().get('cx',0)),depth=int(T.depth()),gates=dict(T.count_ops()))
    report("qasm_check",qiskit=qiskit.__version__,checks=raw)
if __name__=='__main__':check()

