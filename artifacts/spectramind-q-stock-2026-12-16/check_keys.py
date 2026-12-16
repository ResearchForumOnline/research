"""Cross-check the 48 project questions without using the model answers or generator.

This is a post-protocol audit. The 16 external items use the OpenAI answer keys.
Run next to questions.json. No ML runtime or third-party Python package is needed.
"""
from pathlib import Path
import json, math, itertools as it
from fractions import Fraction as F
from collections import Counter
cases=json.loads((Path(__file__).parent/'questions.json').read_bytes())
keys={z['id']:z['answer'] for z in cases}
assert __debug__ and len(keys)==64
checked=set()
def check(i,v):
    assert i not in checked and str(v)==keys[i],(i,v,keys.get(i))
    checked.add(i)

# Research methods and mathematical definitions.
only,=[eta for eta,q in it.product(range(1,73),repeat=2)if eta*q==72 and 5*q==45]
check('R01',only)
# For each possible positive q, eta=91/q and theta=39/q suffice.
for q in map(F,['1/13','1/2','1','5/3','1600']):
    assert 91/q*q==91 and 39/q*q==39
check('R02','infinite')
only,=[theta for q,eta,theta in it.product(range(1,43),repeat=3)if (q*eta,q*theta,(q+4)*eta)==(30,42,50)]
check('R03',only)
# A rescaling cannot change the product.
check('R04','yes' if 60==61 else 'no')
move={'+0':('Enter','-0'),'-0':('Seal','0'),'0':('Emerge','+0')}
phase='-0'
for _ in range(17):name,phase=move[phase]
check('R05',name)
phase='0'
for _ in range(29):_,phase=move[phase]
check('R06',phase)
check('R07',sum(i in [1,3,5,6,8,9] and i in [2,3,4,6,7,8]for i in range(1,10)))
check('R08','%.2f'%(sum(max(25,min(80,r)) for r in (5,40,55,96))/400))
check('R09',sum(r>6500 for r in [6500,6501,6490,9500,2000,7000]))
check('R10',(37+8+14+9)-37-9)
check('R11',max({'P':68-16,'T':63-5},key={'P':68-16,'T':63-5}.get))
check('R12',len({q for q,_,_ in it.product(range(34),range(3),range(4))}))
check('R13',(F(11,20)*2+F(7,10))/3)
check('R14',F(54,81-9)*100)
check('R15',len(set(list(it.product(range(23),range(3)))+[(n,0)for n in range(8)])))
check('R16',(12-7)+(15-7))

def pr(vec,indices):
    w=[round((v*v.conjugate()).real)for v in vec]
    return F(sum(w[j] for j in indices),sum(w))
check('Q01',pr([7,-11j],[0]))
check('Q02',pr([2+1j,1-3j],[1]))
check('Q03',F(3,8)-F(5,8))
# Normalisation does not affect a deterministic basis outcome.
def gates(bit,seq):
    a,b=[(1,0),(0,1)][bit]
    for g in seq:
        a,b={'X':(b,a),'H':(a+b,a-b),'Z':(a,-b)}[g]
    assert (a==0)!=(b==0)
    return int(bool(b))
check('Q04',gates(0,'HZH'))
check('Q05',gates(1,'XHHX'))
vec=(1,-1)
check('Q06',next(s for s in [-1,1]if vec[::-1]==tuple(s*v for v in vec)))
check('Q07',F(math.sin(math.pi/6)**2).limit_denominator())
left,right=1,0
right^=left
left^=1
check('Q08',f'{left}{right}')
check('Q09',next(bits[1]for bits in ('00','11')if bits[0]=='1'))
check('Q10',F(sum((a==0) != (b<2)for a,b in it.product(range(5),range(3))),15))
check('Q11',pr([1,2,3,4],[1,2]))
check('Q12','%.2f'%(1-2*.3*.7))
check('Q13',len(list(it.product(range(2),range(2),range(2),range(2),range(2),range(2),range(2),range(3)))))
check('Q14',F(sum(sum(x)==2 for x in it.product((0,1),repeat=5)),32))
check('Q15','yes' if tuple(1j*x for x in (3,4j))==(3j,-4) else 'no')
check('Q16',F(sum([-1]*41+[1]*84),125))
check('L01',7+13+19+25)
check('L02',''.join('cobalt-river'[n]for n in [1,4,7]))
a=[2,5,2,8];b=a[:];a[0]=9;b.append(a[-1]);check('L03',sum(b))
queue=['OAK','PINE','MOSS'];queue.pop(0);queue.append('ASH');queue.append(queue.pop(0));queue.pop(0)
check('L04',queue[0])
check('L05',sorted([(31,'K'),(29,'R'),(32,'P'),(28,'L'),(35,'Z')])[2][1])
check('L06',json.loads('{"outer":{"ref":"KA-08"},"ref":"KT-80","extra":[{"ref":"KM-41"}]}')['outer']['ref'])
check('L07',{'active':'N35','retired':'K52','note':'M88'}['active'])
check('L08',list(Counter([31,12,31,27,12,42,19,27,31]).values()).count(2))
check('L09','yes'if all(not (flint and round_) for flint,blue,round_ in it.product((0,1),repeat=3) if (not flint or blue)and not(blue and round_))else 'no')
painters,gardeners,runners={1},{1,2},{2}
assert painters&gardeners and gardeners&runners and not painters&runners
check('L10','no')
check('L11',next(t for t in range(100)if t>=13 and t-7>=8)+6)
from datetime import datetime,timedelta
check('L12',(datetime(2026,1,1,23,47)+timedelta(minutes=96)).strftime('%H:%M'))
check('L13',sum(sum(x)==3 for x in it.product((0,1),repeat=8)))
check('L14',math.lcm(14,18))
arr=[9,4,8,1,6];arr.reverse()
for _ in range(2):arr.append(arr.pop(0))
check('L15',arr[0])
check('L16',next(k for k in range(363)if 5*k+17==362))
assert len(checked)==48 and set(keys)-checked=={f'G{n:02d}'for n in range(1,17)}
print('Checked all 48 original keys. The other 16 official keys are checked by audit.py with the original input file.')
