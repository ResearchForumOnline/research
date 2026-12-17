"""Two-bit ZBA counter. X on the low bit, Y on the high bit at readout."""
from qiskit import QuantumCircuit,qasm2
from qiskit.quantum_info import Statevector
from core import ROOT,report
def run():
    counts={}
    for n in (0,1,3,4):
        c=QuantumCircuit(2,2)
        c.h([0,1])
        for i in range(n):
            c.z(0)
            c.s(1)
        c.h(0)
        c.sdg(1)
        c.h(1)
        v=Statevector.from_instruction(c)
        v.seed(230+n)
        z={str(k):int(w) for k,w in v.sample_counts(4096).items()}
        decode=lambda b:0 if b[-1]=='0' else 1 if b[0]=='0' else 3
        assert all(decode(k)==n%4 for k in z)
        counts[n]=z
        c.measure([0,1],[0,1])
        import sys
        p=ROOT/'circuits'/('marker'+str(n)+'.qasm')
        if '--emit' in sys.argv:p.write_text(qasm2.dumps(c)+'\n',encoding="ascii",newline="\n")
        assert Statevector.from_instruction(qasm2.loads(p.read_text()).remove_final_measurements(inplace=False)).equiv(v)
    report('marker',counts=counts,decoding='Return zero if low bit is zero. Otherwise 01 -> 1, 11 -> 3. Extra count four aliases to zero.')
if __name__=='__main__':run()

