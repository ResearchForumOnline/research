"""Independently decode the emitted cQASM and compare all columns on each pair."""
from pathlib import Path
import json,hashlib
import numpy as np
from opensquirrel import Circuit
from opensquirrel.ir import Gate
from design import requested, physical, circuit, Operator, err, qasm, EDGES

def inspect():
    cfg=json.loads(Path('data/Tuna-9.json').read_text())
    plan=json.loads(Path('manifest.json').read_text())
    plan.update(json.loads(Path('isolated.json').read_text()))
    assert cfg['is_hardware'] and cfg['name']=='Tuna-9'
    max_err=0.
    for name,r in plan.items():
        p=Path(f'circuits/{name}.cq')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
        assert p.read_bytes()==qasm(r['arms'],r['edges'],r['state']).encode('ascii')
        program=Circuit.from_string(p.read_text())
        assert dict(program.measurement_to_bit_map)=={str(i):[i] for i in range(9)}
        assert set(program.instruction_count)<=set(cfg['gateset'])
        mat=[np.eye(4,dtype=complex) for i in range(4)]
        for op in program.ir.statements:
            if not isinstance(op,Gate):continue
            indices=op.qubit_indices
            if len(indices)>1:
                assert list(indices) in cfg['topology']
                assert op.name=='CZ'
            where=[j for j,e in enumerate(r['edges']) if set(indices)<=set(e)]
            assert len(where)==1
            j=where[0]
            m=op.matrix.matrix
            if len(indices)==1:
                m=np.kron(np.eye(2),m) if indices[0]==r['edges'][j][0] else np.kron(m,np.eye(2))
            mat[j]=m@mat[j]
        for lane,(k,u) in enumerate(zip(r['arms'],mat)):
            s=r['state'][lane] if isinstance(r['state'],list) else r['state']
            ref=Operator(circuit(physical(requested(k,s)))).data
            dif=err(u,ref)
            assert dif<1e-10,(name,k,dif)
            max_err=max(max_err,dif)
    print('OpenSquirrel vs Qiskit, complete matrices:',sum(len(r['arms']) for r in plan.values()),'maximum spectral difference',max_err)
    for prefix in ('a','b'):
        rs=[plan[prefix+str(i)] for i in range(4)]
        for i in range(4):
            assert len({r['arms'][i] for r in rs})==4
        for r in rs:
            assert set(r['arms'])=={'pair','direct','wall','fixed+' if prefix=='a' else 'fixed-'}
            assert r['shots']==4096 and r['state']=='z+'
    print('Edge and arm balance OK')
if __name__=='__main__': inspect()
