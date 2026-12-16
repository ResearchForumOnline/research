"""Create a self-contained matrix of public QKE outputs. No private examples are read."""
from pathlib import Path
import csv, argparse, hashlib
import numpy as np
from capture import classes,question
def build(source,dest,prior):
    groups=classes()
    if prior:
        with prior.open('r',encoding='utf-8-sig',newline='')as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==422 and {(int(r['a']),int(r['b'])):list(map(int,r['possible_Q_in_1_to_8'].split()))for r in rows}==groups
    pairs=np.array(list(groups),dtype=np.int32)
    blocks=[]
    for i in range(422):
        with np.load(source/f'qke-{i:03d}.npz',allow_pickle=False)as item:
            blocks.append((item['h'],item['digit'],item['mx'],item['lse']))
    h,z,mx,lse=map(np.vstack,zip(*blocks))
    assert h.shape==(422,2048) and z.shape==(422,8)
    args=dict(h=h,z=z,other_max=mx.ravel(),other_lse=lse.ravel(),pairs=pairs)
    assert all(np.isfinite(v).all()for v in args.values())
    np.savez_compressed(dest,**args)
    print('Public keys',len(pairs),'source rows',sum(map(len,groups.values())),'SHA-256',hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['source','dest']:p.add_argument(k,type=Path)
    p.add_argument('--prior',type=Path)
    args=p.parse_args();build(**vars(args))
