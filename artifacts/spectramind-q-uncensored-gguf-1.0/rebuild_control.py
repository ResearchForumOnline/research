"""Reconstruct a no-update GGUF with the exact precision and template of its paired model.
Python 3.11+ and NumPy. Supply a local Q8_0 file, a directory of extracted ranges, or --fetch.
Without --output the control is hashed and discarded. This script never edits a model in place.
"""
import argparse, hashlib, json, sys, urllib.request, time
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
data=json.loads((ROOT/'weights.json').read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def require(test,msg):
    if not test:raise ValueError(msg)

def fetch(pos,n):
    url=data['Q8_url']
    require(url.startswith('https://huggingface.co/AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF/resolve/726ee5fe760f14ab5cc2e28851e680cf5bdf96a9/'),'Unexpected parent')
    ends=f'{pos}-{pos+n-1}'
    for attempt in range(4):
        try:
            req=urllib.request.Request(url+f'?part={pos}&retry={attempt}',headers={'Range':'bytes='+ends})
            with urllib.request.urlopen(req,timeout=100) as r:
                require(r.status==206 and r.headers['Content-Range']==f"bytes {ends}/{data['Q8_bytes']}",'Unexpected range')
                return r.read(n+1)
        except OSError:
            if attempt==3:raise
            time.sleep(2**attempt)

def original(key,args):
    p=data['source_tensors'][key]
    pos=p['offset'];n=p['bytes']
    if args.cache:raw=(args.cache/key).read_bytes()
    elif args.q8:
        with args.q8.open('rb') as f:
            f.seek(pos)
            raw=f.read(n)
    else:raw=fetch(pos,n)
    require(len(raw)==n and digest(raw)==p['sha256'],'Source tensor mismatch: '+key)
    block=np.frombuffer(raw,dtype='u1').reshape(-1,34)
    scale=block[:,:2].copy().view('<f2').astype(np.float32)
    return (scale*block[:,2:].view('i1')).astype('<f2').tobytes()

def rebuild(args):
    tag=args.size
    layout=data['layouts'][tag]
    require(args.model.stat().st_size==layout['bytes'],'Wrong input size')
    label=layout['label'].encode()
    mark=f'Control {tag} - zero update matched precision'.encode().ljust(len(label))
    adapter=layout['adapter_sha256'].encode()
    temp=args.output.with_name(args.output.name+'.partial') if args.output else None
    if args.output and args.output.exists():raise FileExistsError(args.output)
    h=hashlib.sha256()
    source=hashlib.sha256()
    frozen=hashlib.sha256()
    def emit(b):
        h.update(b)
        if fo:fo.write(b)
    def read(n):
        b=fi.read(n)
        require(len(b)==n,'Incomplete release')
        source.update(b)
        return b
    def copy_until(stop):
        require(fi.tell()<=stop<=layout['bytes'],'Invalid tensor offsets')
        while fi.tell()<stop:
            b=read(min(stop-fi.tell(),8*1024*1024))
            frozen.update(b)
            emit(b)
    fo=temp.open('xb') if temp else None
    try:
        with args.model.open('rb') as fi:
            raw=read(layout['header_bytes'])
            require(raw.count(label)==raw.count(adapter)==1 and len(mark)==len(label),'Unexpected GGUF metadata')
            emit(raw.replace(label,mark).replace(adapter,b'0'*64))
            for key,offset in sorted(layout['offsets'].items(),key=lambda pair:pair[1]):
                copy_until(offset)
                matrix=original(key,args)
                require(matrix!=read(len(matrix)),'Unexpected unchanged target')
                emit(matrix)
            copy_until(layout['bytes'])
        require(source.hexdigest()==layout['sha256'],'Release hash mismatch')
        require(frozen.hexdigest()==layout['frozen_sha256'],'Unmodified tensor hash mismatch')
        require(h.hexdigest()==layout['control_sha256'],'Control hash mismatch')
    finally:
        if fo:fo.close()
    if temp:
        import os
        os.link(temp,args.output)
        temp.unlink()
    print(tag,'verified control',h.hexdigest(),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('size',choices=data['layouts'])
    p.add_argument('model',type=Path)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--q8',type=Path)
    group.add_argument('--cache',type=Path,help='Tensor directory, one exact Q8_0 range per tensor name')
    group.add_argument('--fetch',action='store_true',help='Download 48 verified ranges from the parent model')
    p.add_argument('--output',type=Path)
    rebuild(p.parse_args())
