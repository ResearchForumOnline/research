"""Generate the follow-up using only one physical connection at a time."""
from pathlib import Path
import random,json,hashlib
from design import EDGES,qasm
from opensquirrel import Circuit
from cqasm.v3x import Analyzer

def generate():
    rng=random.Random(20261217)
    slots=[(link,s) for link in [(0,1),(1,0),(5,2),(2,5)] for s in ['+','-']]
    rng.shuffle(slots)
    plan={}
    for n,(edge,sign) in enumerate(slots):
        arms=['direct','wall','pair','fixed'+sign,'peak'+sign]
        rng.shuffle(arms)
        for m,k in enumerate(arms):
            name=f'i{n}{m}'
            script=qasm([k],[edge],'z+')
            checked=Analyzer().analyze_string(script)
            assert not isinstance(checked,list)
            parsed=Circuit.from_string(script)
            assert parsed.interaction_graph=={tuple(sorted(edge)):{'direct':1,'wall':10,'pair':4,'fixed':10,'peak':2}[k.rstrip('+-')]}
            assert len(parsed.measurement_to_bit_map)==9
            p=Path('circuits',name+'.cq')
            if p.exists():assert p.read_bytes()==script.encode('ascii')
            else:p.write_bytes(script.encode('ascii'))
            plan[name]=dict(arms=[k],edges=[edge],state='z+',shots=1024,sign=sign,block=n,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    path=Path('isolated.json')
    if path.exists():assert json.loads(path.read_text())==json.loads(json.dumps(plan))
    path.write_text(json.dumps(plan,indent=2)+'\n')
    print('Single-pair experiment:',len(plan),'files. Scheduled layout/sign',slots)
if __name__=='__main__':generate()
