"""Validate the exact head inputs for llama.cpp b12969 on this Windows CPU backend."""
from pathlib import Path
import argparse, numpy as np
import os,ctypes as C
from capture import bind,P,I
from gguf_info import output_info

def verify(lib,model,folder,private=False):
    start,_=output_info(model)
    dlls=os.add_dll_directory(str(lib.resolve()))
    cpu=C.CDLL(str(lib/'ggml-cpu-haswell.dll'))
    bind(cpu,'ggml_cpu_init',None)()
    core=C.CDLL(str(lib/'ggml-base.dll'))
    class Type(C.Structure):
        _fields_=[('name',C.c_char_p),('b',C.c_int64),('interleave',C.c_int64),('size',C.c_size_t),('quant',C.c_bool),('tofloat',P),('fromfloat',P)]
    specs=bind(core,'ggml_get_type_traits',C.POINTER(Type),I)
    q6=specs(14).contents
    assert q6.size==210 and q6.b==256
    assert np.load(folder/'digits.npy').tolist()==list(range(16,24))
    mat=np.empty((8,2048),np.float32)
    with model.open('rb')as f:
        f.seek(start+16*1680)
        b=C.create_string_buffer(f.read(8*1680))
    C.CFUNCTYPE(None,P,P,C.c_int64)(q6.tofloat)(b,mat.ctypes.data,mat.size)
    for k,n in [('qke',422)]+([('dev',28),('train',370)] if private else []):
        files=sorted(folder.glob(k+'-*.npz'))
        assert len(files)==n,(k,len(files))
        vals=[]
        for file in files:
            with np.load(file)as r:
                vals.append((r['h'],r['digit']))
        H,z=map(np.vstack,zip(*vals))
        zz=H@mat.T
        err=np.abs(zz-z)
        print(k,'tokens',len(z),'scores',err.size,'max abs',float(err.max()),'mean abs',float(err.mean()))
        # Separate batch shapes can select different activation arithmetic.
        if k=='qke':assert err.max()<0.001
        else:assert np.corrcoef(zz.ravel(),z.ravel())[0,1]>0.999
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ['lib','model','folder']:p.add_argument(key,type=Path)
    p.add_argument('--private',action='store_true')
    args=p.parse_args()
    verify(**vars(args))
