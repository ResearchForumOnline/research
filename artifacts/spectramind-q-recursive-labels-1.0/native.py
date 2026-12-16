"""Replay the whole-grid updates in the real llama.cpp runtime at four fixed inputs.
The temporary LoRA factors encode the eight output-row increments exactly in float32.
The base GGUF is opened read-only. No production adapter is installed.
"""
from capture import *
from train import markers, csvout
import tempfile,struct
TEST=[(1,1),(6,6),(6,12),(64,64)]
def pack(path,w):
    def word(x):return struct.pack('<I',x)
    def wide(x):return struct.pack('<Q',x)
    def string(s):return wide(len(s.encode()))+s.encode()
    def pad(data):return data+b'\x00'*(-len(data)%32)
    # delta matrix = B A. Only rows 16 to 23 are nonzero.
    a=w.T.astype('<f4').tobytes()
    b=np.zeros((248320,8),dtype='<f4')
    b[16:24]=np.eye(8)
    header=b'GGUF'+word(3)+wide(2)+wide(4)
    for key,v in [('general.type','adapter'),('general.architecture','qwen4exp'),('adapter.type','lora')]:
        header+=string(key)+word(8)+string(v)
    header+=string('adapter.lora.alpha')+word(6)+struct.pack('<f',8.)
    for suffix,ne0,ne1,off in [('a',2048,8,0),('b',8,248320,len(pad(a)))]:
        header+=string('output.weight.lora_'+suffix)+word(2)+wide(ne0)+wide(ne1)+word(0)+wide(off)
    path.write_bytes(pad(header)+pad(a)+b.tobytes())
def replay(lib,model,template,matrix,weights,out,default_kernel=False):
    # Native results must use the same Vulkan backend configuration as capture.
    # The flag repeats the alternate default-kernel comparison.
    if default_kernel:os.environ.pop('GGML_VK_DISABLE_COOPMAT2',None)
    else:os.environ.setdefault('GGML_VK_DISABLE_COOPMAT2','1')
    session={}
    render=chat(template.read_bytes())
    rt=Engine(lib,model,12)
    pairs=list(classes())
    attach=bind(rt.ll,'llama_set_adapters_lora',I,P,P,C.c_size_t,P)
    load=bind(rt.ll,'llama_adapter_lora_init',P,P,C.c_char_p)
    drop=bind(rt.ll,'llama_adapter_lora_free',None,P)
    sc=C.c_float(1.)
    inputs=[rt.tokens(render([{'role':'user','content':question(a,b)}])) for a,b in pairs]
    ref=np.load(matrix)
    ids=[pairs.index(p)for p in TEST]
    expected=ref['z'][ids].astype(float)
    H=ref['h'][ids].astype(float)
    rows=[['arm','round','a','b','cached_choice','native_choice','max_logit_gap','max_feature_gap']]
    try:
        if not default_kernel:rows[0]+=['same_session_choice','same_session_logit_gap']
        rt.set_prefix(os.path.commonprefix([s[:-1] for s in inputs]))
        with tempfile.TemporaryDirectory(dir=weights)as tmp:
            for a,i in markers():
                w=np.load(weights/f'{a}{i}.npy')
                handle=None
                if a!='base':
                    path=Path(tmp)/f'{a}{i}.gguf'
                    pack(path,w)
                    handle=load(rt.model,os.fsencode(path.resolve()))
                    if not handle:raise ValueError('Adapter failed to load')
                    vec=(P*1)(handle)
                    assert attach(rt.ctx,vec,1,C.byref(sc))==0
                for j,index in enumerate(ids):
                    read=rt.sample(inputs[index],[16])
                    actual=read['digit'][0].astype(float)
                    computed=expected[j]+H[j]@w
                    delta=float(np.abs(actual-computed).max())
                    dh=float(np.abs(read['h'][0]-H[j]).max())
                    rows.append([a,i,*pairs[index],1+int(computed.argmax()),1+int(actual.argmax()),f'{delta:.9f}',f'{dh:.9f}'])
                    if a=='base':session[j]=(actual.copy(),read['h'][0].astype(float))
                    if not default_kernel:
                        base,feature=session[j]
                        local=base+feature@w
                        rows[-1]+=[1+int(local.argmax()),f'{np.max(np.abs(local-actual)):.9f}']
                csvout(out,rows)
                if handle:
                    assert attach(rt.ctx,None,0,None)==0
                    drop(handle)
                    path.unlink()
                print(a,i,'rows',len(rows)-1,'max score gap',max(float(x[rows[0].index('max_logit_gap')])for x in rows[1:]),flush=True)
    finally:rt.close()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['lib','model','template','matrix','weights','out']:p.add_argument(k,type=Path)
    p.add_argument('--default-kernel',action='store_true')
    replay(**vars(p.parse_args()))
