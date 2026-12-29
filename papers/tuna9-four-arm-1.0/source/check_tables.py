"""Additional checks of observations, grouped errors, circular errors and sensitivity, offline."""
from pathlib import Path
from math import sqrt, hypot, pi, sin, cos, atan2, degrees, fsum
from statistics import median
import json
p=Path(__file__).resolve().parent/'data'
def read(n):return json.loads((p/(n+'.json')).read_bytes())
def check(x,y):assert abs(x-y)<1e-12,(x,y)
def rms(vals):return sqrt(fsum(x*x for x in vals)/len(vals))
assert __debug__
physical=read('scores')['hardware']
rows=physical['rows']
assert len(rows)==80
for group,breakdown in physical['breakdown'].items():
    for label,r in breakdown.items():
        part=[v for v in rows if str(v[group])==label]
        check(rms([v['N0']-v['N1'] for v in part]),r['nearest_repeat_rmse'])
        for family in ('nearest','bracket'):
            err=[v[family]-v['ideal'] for v in part]
            check(rms(err),r[family]['rmse'])
            check(sum(map(abs,err))/len(err),r[family]['mae'])
            check(max(map(abs,err)),r[family]['max_abs'])
            assert len(err)==r[family]['n']
n=[x for x in rows if x['wire']==0]
for mode,pct in [('nearest',98.97),('bracket',99.11)]:
    sq=lambda w:fsum((v[mode]-v['ideal'])**2 for v in w)
    assert round(100*sq(n)/sq(rows),2)==pct
    data=read('matched-controls')['remaining'][mode]['unit_median']
    ids=[i for i in range(10) if i!=4]
    d=dict(zip(ids,data['per_radius']))
    omit=[rms([d[i] for i in ids if i%4!=q]) for q in range(4)]
    print('Later nine settings, omit orientations in order 0..3',mode,[round(x,6) for x in omit])
    assert [round(min(omit),6),round(max(omit),6)]==([0.019778,0.022869] if mode=='nearest' else [0.006205,0.009562])
    phases=[]
    for i in ids:
        w=[k[mode] for k in rows if k['radius']==i]
        z=[complex(x,y)*(-1j)**j for j,(x,y) in enumerate(zip(w[::2],w[1::2]))]
        theta=(7-4*i)*pi/32
        m=complex(median(x.real for x in z),median(x.imag for x in z))
        u=m/abs(m) if abs(m)>1e-12 else 0j
        delta=u*complex(cos(theta),-sin(theta))
        phases.append(abs(degrees(atan2(delta.imag,delta.real))) if abs(m)>1e-12 else 180)
        check(abs(u-complex(cos(theta),sin(theta)))/sqrt(2),d[i])
    summary=read('secondary')['remaining'][mode]['overall']['unit_median']
    check(max(phases),summary['max_angle_deg'])
    check(sum(phases)/len(phases),summary['mean_angle_deg'])
    for group in ('combined','remaining'):
        for method,values in read('matched-controls')[group][mode].items():
            xs=values['per_radius']
            leaves=[rms(xs[:j]+xs[j+1:]) for j in range(len(xs))]
            for x,y in zip([min(leaves),max(leaves)],values['delete_one_range']):check(x,y)
assert sum(abs(v['bracket']-v['ideal'])<abs(v['nearest']-v['ideal']) for v in rows)==47
all_wires=[0,1,2,3,4,5,6,8]
sat=[(t,q) for t,j in enumerate(read('observations')['jobs']) for q in all_wires if sum(v for u,v in j['hist'].items() if u[-q-1]=='1') in [0,100000]]
assert sat==[(j,0) for j in range(15)]
assert max(row['absolute_delta'] for group in read('crosscheck').values() for row in group)<1.3e-15
assert round(100*read('audit')['one_coordinate_share'],2)==97.96
print('Validated saturation, grouped and circular errors, delete-one and orientation sensitivities.')
