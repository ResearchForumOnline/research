"""Diagnostic checks separate from the locked arrival comparison."""
from design import *
def extended():
    plans=[]
    for i,(label,states) in enumerate([('c',['z+','z-','x+','x-']),('d',['x-','x+','y+','y-']),('e',['y-','y+','z-','z+'])]):
        arms=['pair','direct','wall','peak+']
        arms=arms[i:]+arms[:i]
        plans+=latin(label,arms,EDGES,states,2048)
    plans+=latin('p',['one','mid','three','two'],EDGES,'z+',2048)
    for edge in range(4):
        for kind in ('wall','pair','direct','peak+'):
            keys=[s[edge][0] for name,k,e,s,n in plans if name[0]!='p' and k[edge]==kind]
            assert sorted(keys)==['x','y','z']
    for kind in ('wall','pair','direct','peak+'):
        assert all(sum(s[k.index(kind)]==v for name,k,e,s,n in plans if name[0]!='p')==2 for v in ('z+','z-','x+','x-','y+','y-'))
    plans+=latin('f',list(AXES),EDGES,'z+',2048)
    for k,(a,b) in AXES.items():
        u=Operator(circuit(physical(entries(k)))).data
        assert abs(abs(u[1,0])**2-math.cos(math.radians(b-a)/2)**2)<1e-12
    build(plans)
    print('Checked all phase probes, arm by axis by edge, and prefix plans.')
if __name__=='__main__':extended()
