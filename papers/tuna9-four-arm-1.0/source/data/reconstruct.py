"""Recompute the full physical results with Python 3.10 or later and no external packages."""
from pathlib import Path
from math import sin, cos, floor, pi, hypot, sqrt, fsum
from statistics import median
import json,hashlib

ROOT=Path(__file__).resolve().parent
WIRES=(0,1,2,3,4,5,6,8)
LEGS=('N0','N1','L','U')
SHOTS=100000
if not __debug__:raise RuntimeError('Run with assertions enabled')
def read(name):return json.loads((ROOT/name).read_bytes())

def reconstruct(data):
    assert data['backend']=='Tuna-9' and data['protocol']=='710145872e342fce3c65aa822a20c1527a831f4260f01edf0f3d9f3c9cb1d00c'
    assert len(data['jobs'])==40
    tables={}
    for job in data['jobs']:
        i,leg,h=job['radius'],job['leg'],job['hist']
        assert type(i)==int and i in range(10) and leg in LEGS and (i,leg) not in tables
        assert len(h)<=512 and sum(h.values())==SHOTS
        assert all(len(s)==9 and set(s)<={'0','1'} and type(v)==int and v>=0 for s,v in h.items())
        lines=['version 3.0','qubit[9] q','bit[9] b']
        vals=[]
        for k in range(8):
            arm,axis=divmod(k,2)
            wire=WIRES[(i+k)%8]
            theta=(7-4*i+16*arm-16*axis)*pi/32
            tick=(7-4*i+16*arm-16*axis)*9/8
            lo=floor(tick)
            upper=lo+1
            grid=lo if leg=='L' else upper if leg=='U' else round(tick)
            angle=((grid+36)%72-36)*pi/36
            lines.append(f'Ry({angle:.16f}) q[{wire}]')
            ones=sum(n for s,n in h.items() if int(s,2)&(1<<wire))
            vals.append((SHOTS-2*ones)/SHOTS)
        payload='\n'.join(lines+['barrier q','b = measure q','']).encode('ascii')
        assert hashlib.sha256(payload).hexdigest()==job['circuit_sha256']
        tables[i,leg]=vals
    errors={}
    for i in range(10):
        ideal=[]
        methods={'nearest':[],'bracket':[]}
        for k in range(8):
            j,axis=divmod(k,2)
            theta=(7-4*i+16*(j-axis))*pi/32
            lower=floor(theta*36/pi)*pi/36
            a=sin(lower+pi/36-theta)/sin(pi/36)
            b=sin(theta-lower)/sin(pi/36)
            ideal.append(cos(theta))
            methods['nearest'].append((tables[i,'N0'][k]+tables[i,'N1'][k])/2)
            methods['bracket'].append(a*tables[i,'L'][k]+b*tables[i,'U'][k])
        for name,values in methods.items():
            z=[complex(a,b)*((-1j)**j) for j,(a,b) in enumerate(zip(values[::2],values[1::2]))]
            m=complex(median(x.real for x in z),median(x.imag for x in z))
            direction=m/abs(m) if abs(m)>1e-12 else 0j
            projected=[]
            for j in range(4):
                v=direction*(1j**j)
                projected.extend((v.real,v.imag))
            for tag,series in [('raw',values),('unit_median',projected)]:
                errors[i,name,tag]=[(p-v)**2 for p,v in zip(series,ideal)]
    out={}
    for group,ids in [('all',list(range(10))),('remaining',[i for i in range(10) if i!=4])]:
        out[group]={}
        for name in ('nearest','bracket'):
            out[group][name]={}
            for method in ('raw','unit_median'):
                sq=[v for i in ids for v in errors[i,name,method]]
                out[group][name][method]=sqrt(fsum(sq)/len(sq))
    return out

if __name__=='__main__':
    result=reconstruct(read('observations.json'))
    ref=read('expected.json')
    for group in result:
        for key in result[group]:
            for kind,v in result[group][key].items():
                assert abs(v-ref[group][key][kind])<1e-12
    print('40 circuits, 4,000,000 physical shots, all and nine later radius blocks verified.')
    print(json.dumps(result,indent=2))
