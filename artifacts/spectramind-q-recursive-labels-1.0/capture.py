"""Extract output features for selective language-model head fine-tuning.
Compile bridge.c against llama.cpp 74e7f4465. See README.md. Only public QKE
rows go into the public replay. Source material for the private retention
audit stays on the originating machine.
"""
from pathlib import Path
import os, sys, time, json, csv, ctypes as C, hashlib, argparse, itertools
import numpy as np
from jinja2.sandbox import ImmutableSandboxedEnvironment
from collections import defaultdict

SHA='714ef140c7618cd8f988097fbd2ae4923b097adafb98f8b7efe57eca7418d1a2'
TEMPLATE='ae035b290765e6bc1a1a988bcf9a9652a5ed8520e877dbef3af283197f9d7ce6'
DATA={'train':'ac83b5d43f9155224b8cb3cd0a41b846cf566c11cdfb6b7b7b8a3dc62d48be18',
      'dev':'12e830f384110b28874ae8e0b97641db1d0464522fe38272ea478dd2d783a83e'}
def question(a,b):
    return ('Q, eta and theta are integers from 1 to 8. Q times eta and Q times theta are given. '
            'Predict Q. If several values fit, choose one. Reply with a single digit.\n'
            f'Products: {a}, {b}\nQ =')
def classes():
    d=defaultdict(list)
    for q,u,v in itertools.product(range(1,9),repeat=3):
        d[q*u,q*v].append(q)
    assert len(d)==422
    return dict(sorted(d.items()))
def chat(raw):
    assert hashlib.sha256(raw).hexdigest()==TEMPLATE
    s=raw.decode().replace('{%- generation -%}','').replace('{%- endgeneration -%}','')
    env=ImmutableSandboxedEnvironment(trim_blocks=True,lstrip_blocks=True,extensions=['jinja2.ext.loopcontrols'])
    def fail(s):raise ValueError(s)
    env.globals['raise_exception']=fail
    env.filters['tojson']=lambda v,**kw: json.dumps(v,ensure_ascii=False,**kw)
    tmpl=env.from_string(s)
    def render(messages,tools=None,gen=True):
        return tmpl.render(messages=messages,tools=tools or None,add_generation_prompt=gen,enable_thinking=False,reasoning_effort='off')
    return render

I=C.c_int32; P=C.c_void_p; B=C.c_bool; F=C.POINTER(C.c_float)
def bind(lib,name,result,*args):
    f=getattr(lib,name);f.argtypes=list(args);f.restype=result
    return f
class Engine:
    def __init__(self,lib,model,ngl):
        self.lib=lib=lib.resolve()
        self.path=os.add_dll_directory(str(lib))
        self.gg=gg=C.CDLL(str(lib/'ggml.dll'))
        self.ll=ll=C.CDLL(str(lib/'llama.dll'))
        self.bridge=cc=C.CDLL(str(Path('bridge.dll').resolve()))
        bind(gg,'ggml_backend_load_all_from_path',None,C.c_char_p)(os.fsencode(lib))
        bind(ll,'llama_backend_init',None)()
        self.model=m=bind(cc,'open_q',P,P,P,C.c_char_p,I)(ll.llama_model_default_params,ll.llama_model_load_from_file,os.fsencode(model),ngl)
        if not m:raise RuntimeError('Model open failed')
        self.vocab=bind(ll,'llama_model_get_vocab',P,P)(m)
        self.n=bind(ll,'llama_vocab_n_tokens',I,P)(self.vocab)
        self.d=bind(ll,'llama_model_n_embd_out',I,P)(m)
        print('Model',self.n,self.d,flush=True)
        assert (self.n,self.d)==(248320,8192)
        self.d=2048
        self.core=C.CDLL(str(lib/'ggml-base.dll'))
        self.ctx=ctx=bind(cc,'make_context',P,P,P,P,I,P)(ll.llama_context_default_params,ll.llama_init_from_model,m,4,self.core.ggml_backend_tensor_get)
        if not ctx:raise RuntimeError('Context failed')
        self.mem=bind(ll,'llama_get_memory',P,P)(ctx)
        self.clear=bind(ll,'llama_memory_clear',None,P,B)
        self.copy=bind(ll,'llama_memory_seq_cp',None,P,I,I,I,I)
        self.remove=bind(ll,'llama_memory_seq_rm',B,P,I,I,I)
        self.toggle=bind(ll,'llama_set_embeddings',None,P,B)
        self.run=bind(cc,'run_block',I,P,P,P,I,I,I,I)
        self.get_h=bind(cc,'get_rows',F,I)
        self.count=bind(cc,'got',I)
        self.get_z=bind(ll,'llama_get_logits',F,P)
        self.tok=bind(ll,'llama_tokenize',I,P,C.c_char_p,I,P,I,B,B)
        self.digits=[self.tokens(str(j))for j in range(1,9)]
        assert all(len(s)==1 for s in self.digits)
        self.digits=np.array(self.digits).ravel()
        self.prefix=[]
        print('Digit token ids',self.digits,flush=True)
    def close(self):
        bind(self.ll,'llama_free',None,P)(self.ctx)
        bind(self.ll,'llama_model_free',None,P)(self.model)
        bind(self.ll,'llama_backend_free',None)()
    def tokens(self,s):
        raw=s.encode()
        out=np.empty(len(raw)+24,dtype=np.int32)
        n=self.tok(self.vocab,raw,len(raw),out.ctypes.data,len(out),False,True)
        assert 0<n<=len(out)
        return out[:n].tolist()
    def forward(self,tokens,start,seq,outputs):
        # Only the suffix containing supervised positions needs logits.
        for i in range(0,len(tokens),128):
            x=np.array(tokens[i:i+128],dtype=np.int32)
            need=max(1,i+len(x)-max(i,len(tokens)-outputs))
            rc=self.run(self.ll.llama_decode,self.ctx,x.ctypes.data,len(x),i+start,seq,need)
            if rc:raise ValueError(f'decode failed {rc}')
            if outputs:
                buf=self.get_h(need)
                if not buf:raise RuntimeError(f"Missing features, got {self.count()}, expected {need}")
                h=np.ctypeslib.as_array(buf,shape=(need,self.d))
                z=np.ctypeslib.as_array(self.get_z(self.ctx),shape=(need,self.n))
                yield h,z,i+len(x)-need
    def set_prefix(self,p):
        self.clear(self.mem,True)
        self.prefix=p
        list(self.forward(p,0,0,False))
    def sample(self,prompt,gold):
        assert prompt[:len(self.prefix)]==self.prefix and len(prompt)>len(self.prefix)
        assert self.remove(self.mem,1,-1,-1)
        if self.prefix:self.copy(self.mem,0,1,-1,-1)
        # Teacher forcing, one output per reference token. Never consume the token being scored.
        x=prompt[len(self.prefix):]+gold[:-1]
        offset=len(prompt)-len(self.prefix)-1
        seq=[];before=0
        for h,z,before in self.forward(x,len(self.prefix),1,len(gold)):
            first=max(0,offset-before)
            start=max(0,before-offset)
            # before indexes the first emitted token, including any skipped prefix.
            if first>=len(h):continue
            y=z[first:].copy()
            hh=h[first:].copy()
            targets=np.array(gold[start:start+len(y)],dtype=np.int32)
            assert np.isfinite(hh).all() and np.isfinite(y).all()
            actual=y[np.arange(len(y)),targets].copy()
            digit=y[:,self.digits].copy()
            y[:,self.digits]=-np.inf
            top=y.argmax(1)
            mx=y[np.arange(len(y)),top].copy()
            lse=mx+np.log(np.exp(y-mx[:,None]).sum(1,dtype='float64'))
            seq.append((hh,digit,targets,actual,top,mx,lse))
        result={k:np.concatenate(v,axis=0) for k,v in zip(['h','digit','target','actual','top','mx','lse'],zip(*seq))}
        assert len(result['h'])==len(gold) and (result['target']==gold).all()
        return result

def jobs(render,src):
    for i,(a,b) in enumerate(classes()):
        yield 'qke',i,render([{'role':'user','content':question(a,b)}]),None
    if src:
        for k,sha in DATA.items():
            data=(src/(k+'.jsonl')).read_bytes()
            assert hashlib.sha256(data).hexdigest()==sha
            for i,line in enumerate(data.splitlines()):
                r=json.loads(line)
                m=r['messages']
                p=render(m[:-1],r['tools'])
                f=render(m,r['tools'],False).removesuffix('\n')
                assert f.startswith(p) and f.endswith('<|im_end|>'),(k,i)
                yield k,i,p,f
def main():
    parser=argparse.ArgumentParser()
    for k in ['lib','model','template','out']:parser.add_argument(k,type=Path)
    parser.add_argument('--private',type=Path)
    parser.add_argument('--ngl',type=int,default=12)
    parser.add_argument('--prehashed',action='store_true')
    a=parser.parse_args()
    # Match the Vulkan configuration used to extract the published matrix.
    os.environ.setdefault('GGML_VK_DISABLE_COOPMAT2','1')
    if not a.prehashed:
        with a.model.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==SHA
    render=chat(a.template.read_bytes())
    inputs=list(jobs(render,a.private))
    print('Inputs',len(inputs),flush=True)
    rt=Engine(a.lib,a.model,a.ngl)
    try:
        data=[]
        for k,i,p,f in inputs:
            x=rt.tokens(p)
            if f:
                ids=rt.tokens(f)
                assert ids[:len(x)]==x and len(ids)>len(x),(k,i)
                y=ids[len(x):]
            else:y=[int(rt.digits[0])]
            data.append((k,i,x,y))
        import os.path
        a.out.mkdir(exist_ok=True,parents=True)
        np.save(a.out/'digits.npy',rt.digits)
        for section in ['qke','dev','train']:
            rows=[r for r in data if r[0]==section]
            if not rows:continue
            prefix=os.path.commonprefix([r[2][:-1] for r in rows])
            print(section,'prefix',len(prefix),'remaining',sum(len(p)+len(y)-1-len(prefix) for k,i,p,y in rows),flush=True)
            pending=[r for r in rows if not (a.out/f'{section}-{r[1]:03d}.npz').exists()]
            if not pending:continue
            rt.set_prefix(prefix)
            tick=time.perf_counter()
            for j,(k,i,x,y) in enumerate(pending):
                output=rt.sample(x,y)
                tmp=a.out/'pending.npz'
                np.savez(tmp,**output)
                tmp.replace(a.out/f'{k}-{i:03d}.npz')
                if j<3 or (j+1)%10==0 or j==len(pending)-1:
                    print(k,j+1,'of',len(pending),'elapsed',round(time.perf_counter()-tick,1),flush=True)
    finally:rt.close()
if __name__=='__main__':main()
