"""Run a control or tuned model with the original prompts. Use only a trusted llama-server.
Example: python replay.py Q5 /path/to/llama-server /path/to/model.gguf new-results
Add --control to use the reconstructed, precision-matched control for the same size.
"""
import hashlib,time,socket,subprocess,urllib.request,urllib.error,sys,os,secrets,json,datetime,contextlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
def read(name):return json.loads(Path(name).read_bytes())
def log(*args):print(time.strftime('%H:%M:%S'),*args,flush=True)
def encode(d):return (json.dumps(d,ensure_ascii=False,sort_keys=True)+'\n').encode('utf-8')
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
@contextlib.contextmanager
def server(tag,model,template=None):
    if digest(TOOL.read_bytes())!='e2043b647441edcae998ba937673116c11646ff313532cd095660bb5f8d0dc7b':
        log('Your engine differs from the measured Windows binary. Responses may differ.')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    env={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','PATH','HOME','SYSTEMDRIVE','TMP','TEMP','APPDATA','USERPROFILE','LOCALAPPDATA','LANG')}
    secret=secrets.token_urlsafe(32);env['LLAMA_API_KEY']=secret;env['HF_HUB_OFFLINE']='1'
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def query(route,body=None,timeout=600):
        r=urllib.request.Request(f'http://127.0.0.1:{port}/'+route,data=encode(body) if body is not None else None,
           headers={'Authorization':'Bearer '+secret,'Content-Type':'application/json'})
        try:
            with opener.open(r,timeout=timeout) as reply:return json.load(reply)
        except urllib.error.HTTPError:
            raise
    args=['-m',str(model.resolve()),'--offline','--alias','spectramind-glimmer','--host','127.0.0.1','--port',str(port),'--no-webui','--no-slots','--jinja','--parallel','1','-c','2048','-b','256','-ub','128','--no-warmup','--fit','off','--gpu-layers',{'Q2':'17','Q4':'14','Q3':'16','Q5':'12'}[tag],'--threads','4','--threads-batch','4','--reasoning-effort','low','--cache-ram','0','--no-context-shift']
    if template is not None:args+=['--chat-template-file',str(template.resolve())]
    with (dest/'server.log').open('xb') as sf:
        t=time.perf_counter()
        child=subprocess.Popen([str(TOOL),*args],env=env,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),stdout=sf,stderr=subprocess.STDOUT)
        log('server',child.pid,tag)
        try:
            while child.poll() is None and time.perf_counter()-t<900:
                try:
                    if query('health',timeout=4)['status']=='ok':break
                except (OSError,ValueError):pass
                time.sleep(1)
            else:raise RuntimeError('Local engine could not start. Inspect its log.')
            ready=time.perf_counter()-t
            props=query('props')
            expected_template=read(ROOT/'training-result.json')['template_sha256'] if template is None else digest(template.read_bytes())
            served=props['chat_template'].encode()
            # b12969 omits the last LF in /props. Accept only these exact byte sequences.
            assert expected_template in (digest(served),digest(served+b'\n'))
            log('ready',round(ready,1),'s')
            yield query,ready,args
        finally:
            if child.poll() is None:
                child.terminate()
                try:child.wait(timeout=20)
                except subprocess.TimeoutExpired:child.kill();child.wait()
def prefix(query,prompt):
    settings=dict(model='spectramind-glimmer',messages=[dict(role='user',content=prompt)],chat_template_kwargs={'reasoning_effort':'low','current_date':'2026-12-21'},add_generation_prompt=True)
    rendered=query('apply-template',settings)['prompt']
    anchor='<|start|>assistant'
    assert anchor in rendered and prompt in rendered and 'Reasoning strength: 8.' in rendered,repr(rendered[-140:])
    # Force a direct visible reply in exactly the format used for supervision.
    pre=rendered.rsplit(anchor,1)[0]+anchor+' to=user<|message|>'
    ids=query('tokenize',dict(content=pre,add_special=False,parse_special=True))['tokens']
    if ids[0]!=200000:ids.insert(0,200000)
    assert ids.count(200000)==1 and ids[-1]==200023 and len(ids)+128<2048
    return ids

def ask(call,prompt):
    ids=prefix(call,prompt)
    t=time.monotonic()
    result=call('completion',dict(prompt=ids,n_predict=128,temperature=0,seed=16432076,stream=False,cache_prompt=True,stop=['<|eot|>','<|end_of_text|>','<|eom|>']))
    elapsed=time.monotonic()-t
    answer=result['content']
    hidden=bool(re.search(r'(?i)^\s*(?:<think>|thinking process:|analysis:|<\|channel\|>analysis|<\|start\|>assistant to=self)',answer))
    end=result['stop_type']
    assert end in ('eos','word','limit')
    return dict(answer='' if hidden else answer,trace_withheld=hidden,finish='length' if end=='limit' else 'stop',tokens=result['timings']['predicted_n'],seconds=round(elapsed,4),input_sha256=digest(encode(ids)))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('size',choices=['Q2','Q3','Q4','Q5'])
    p.add_argument('engine',type=Path)
    p.add_argument('model',type=Path)
    p.add_argument('directory',type=Path)
    p.add_argument('--control',action='store_true')
    opts=p.parse_args()
    if not __debug__:raise SystemExit('Use standard Python without -O')
    TOOL=opts.engine.resolve(strict=True)
    tag=opts.size
    dest=opts.directory
    layout=read(ROOT/'weights.json')['layouts'][tag]
    expected=layout['control_sha256' if opts.control else 'sha256']
    with opts.model.open('rb') as file:
        assert hashlib.file_digest(file,'sha256').hexdigest()==expected,'Wrong model'
    qlist=read(ROOT/'questions.json')
    arm=tag+('-control' if opts.control else '')
    recorded=read(ROOT/'answers.json')[arm]
    assert len(recorded)==len(qlist)==64
    dest.mkdir(parents=True,exist_ok=False)
    count=identical=0
    with server(tag,opts.model) as (query,load_seconds,flags):
        with (dest/'results.jsonl').open('xb') as file:
            for q,r in zip(qlist,recorded):
                assert q['id']==r['id'] and digest(q['prompt'].encode())==r['prompt_sha256']
                reply=ask(query,q['prompt'])
                assert reply['input_sha256']==r['input_sha256'],'Model received different token IDs'
                passed=reply['finish']=='stop' and not reply['trace_withheld'] and reply['answer'].strip()==q['answer']
                identical+=int(reply['answer']==r['answer'])
                count+=int(passed)
                file.write(encode(dict(id=q['id'],arm=arm,model_sha256=expected,exact=passed,**reply)))
                file.flush()
                log(q['id'],'match' if passed else 'miss')
    log('Exact',count,'of 64. Byte-identical replies',identical,'of 64.')
