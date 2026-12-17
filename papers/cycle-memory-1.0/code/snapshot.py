"""Optional local noise test with a historical backend snapshot. Never contacts IBM."""
import qiskit,qiskit_aer,qiskit_ibm_runtime
from qiskit_ibm_runtime.fake_provider import FakeManilaV2
from qiskit_aer import AerSimulator
from qiskit import QuantumCircuit,transpile,qasm2
from core import ROOT,save,report
from statistics import mean

def run():
    backend=FakeManilaV2()
    sim=AerSimulator.from_backend(backend,method='density_matrix',max_parallel_threads=1)
    edges=sorted(set(tuple(map(int,t)) for t in backend.coupling_map.get_edges()))
    src={x:qasm2.loads((ROOT/'circuits'/(x+'.qasm')).read_text()) for x in ['fixed','switch','ticks']}
    # Direct compilation of the same full ideal switched operation:
    # -X on |0,*>; -Z on |1,*>. Implement up to an overall minus sign.
    gate=QuantumCircuit(2,2)
    gate.x(0)
    gate.s(1)
    gate.cy(1,0)
    gate.measure([0,1],[0,1])
    src['direct']=qasm2.loads((ROOT/'circuits'/'direct.qasm').read_text())
    assert src['direct'].remove_final_measurements(inplace=False)==gate.remove_final_measurements(inplace=False)
    from qiskit.quantum_info import Operator
    assert Operator(gate.remove_final_measurements(inplace=False)).equiv(Operator(src['switch'].remove_final_measurements(inplace=False)))
    rows=[]
    for a,pair in enumerate(edges):
        for b,(k,C) in enumerate(src.items()):
            t=transpile(C,backend=backend,initial_layout=list(pair),seed_transpiler=73,optimization_level=1)
            key=5000+4*a+b
            counts=sim.run(t,shots=8192,seed_simulator=key).result().get_counts()
            assert sum(counts.values())==8192
            rows.append(dict(pair='-'.join(map(str,pair)),kind=k,seed=key,cx=t.count_ops().get('cx',0),depth=t.depth(),
                             **{x:counts.get(x,0) for x in ['00','01','10','11']},transfer=counts.get('01',0)/8192))
    save('noise_snapshot',rows)
    vals={k:[r['transfer'] for r in rows if r['kind']==k] for k in src}
    report('snapshot_summary',provider=qiskit_ibm_runtime.__version__,qiskit=qiskit.__version__,
           aer=qiskit_aer.__version__,layout_count=len(edges),
           historic_date=str(backend.properties().last_update_date),
           ranges={k:[min(v),mean(v),max(v)] for k,v in vals.items()},
           switch_beats_static=sum(x>y for x,y in zip(vals['switch'],vals['fixed'])))
if __name__=='__main__':run()

