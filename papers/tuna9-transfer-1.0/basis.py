"""The basis response check written after the order pilot."""
import json,hashlib
from pathlib import Path
from opensquirrel import Circuit
from cqasm.v3x import Analyzer
from collections import Counter
SETS=[[],list(range(9)),[0,3,5,8],[1,2,4,6,7]]
def generate():
    plans={}
    for i,ex in enumerate(SETS):
        name='r'+str(i)
        script='\n'.join(['version 3.0','qubit[9] q','bit[9] b']+['X q[%d]'%j for j in ex]+['barrier q','b = measure q'])+'\n'
        assert not isinstance(Analyzer().analyze_string(script),list)
        assert len(Circuit.from_string(script).measurement_to_bit_map)==9
        q=Path('circuits',name+'.cq')
        if q.exists(): assert q.read_bytes()==script.encode('ascii')
        else:q.write_bytes(script.encode('ascii'))
        plans[name]=dict(excite=ex,shots=2048,sha256=hashlib.sha256(q.read_bytes()).hexdigest())
    Path('basis.json').write_text(json.dumps(plans,indent=2)+'\n')
if __name__=='__main__':generate()
