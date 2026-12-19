"""Replay direct answers from a standalone GGUF. Requires the distributed comparison.html
and builds.json, Python 3.11+ and your own trusted llama-server executable.
Usage: python replay.py Q4 /path/to/llama-server /path/to/new-empty-results
No model downloads or uploads are performed. GPU layer counts match the author run.
"""
import os,sys,time,socket,subprocess,hashlib,contextlib,json,urllib.request,urllib.error,re,secrets
from pathlib import Path
root=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def encode(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True)+'\\n').encode()
def log(*data):print(*data,flush=True)
build=read(root/'builds.json')
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
@contextlib.contextmanager
def server(tag,model,template=None):
    assert TOOL.is_file()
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
        except urllib.error.HTTPError as e:
            if e.code!=503:log('HTTP',e.code,e.read()[:550])
            raise
    args=['-m',str(model.resolve()),'--offline','--alias','spectramind-glimmer','--host','127.0.0.1','--port',str(port),'--no-webui','--no-slots','--jinja','--parallel','1','-c','2048','-b','256','-ub','128','--no-warmup','--fit','off','--gpu-layers',str(build[tag]['gpu_layers']),'--threads','4','--threads-batch','4','--reasoning-effort','low','--cache-ram','0','--no-context-shift']
    if template is not None:args+=['--chat-template-file',str(template.resolve())]
    with (folder/('server-'+tag+'.log')).open('ab') as sf:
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
            expected_template=build[tag]['template_sha256'] if template is None else digest(template.read_bytes())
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
    settings=dict(model='spectramind-glimmer',messages=[dict(role='user',content=prompt)],chat_template_kwargs={'reasoning_effort':'low','current_date':'2026-12-19'},add_generation_prompt=True)
    rendered=query('apply-template',settings)['prompt']
    anchor='<|start|>assistant'
    assert anchor in rendered and prompt in rendered and 'Reasoning strength: 8.' in rendered,repr(rendered[-140:])
    # Force a direct visible reply in exactly the format used for supervision.
    pre=rendered.rsplit(anchor,1)[0]+anchor+' to=user<|message|>'
    ids=query('tokenize',dict(content=pre,add_special=False,parse_special=True))['tokens']
    if ids[0]!=200000:ids.insert(0,200000)
    assert ids.count(200000)==1 and ids[-1]==200023 and len(ids)+128<2048
    return ids
def direct(query,prompt):
    ids=prefix(query,prompt)
    t=time.perf_counter()
    answer=query('completion',dict(prompt=ids,n_predict=128,temperature=0,seed=16432076,stream=False,
                             cache_prompt=True,stop=['<|eot|>','<|end_of_text|>','<|eom|>']))
    elapsed=time.perf_counter()-t
    text=answer['content']
    withheld=bool(re.search(r'(?i)^\s*(?:<think>|thinking process:|analysis:|<\|channel\|>analysis|<\|start\|>assistant to=self)',text))
    end=answer['stop_type']
    assert end in ('limit','eos','word')
    tm=answer['timings']
    return dict(input_sha256=digest(encode(ids)),answer='' if withheld else text,trace_withheld=withheld,finish='length' if end=='limit' else 'stop',
                tokens=tm['predicted_n'],input_tokens=len(ids),seconds=round(elapsed,4),prefill_tokens=tm['prompt_n'],
                prefill_ms=tm['prompt_ms'],generation_ms=tm['predicted_ms'],end=end)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O.')
    tag,exe,destination=sys.argv[1:]
    assert tag in ('Q4','Q5','Q3')
    folder=Path(destination).resolve()
    folder.mkdir(exist_ok=True,parents=True)
    assert not any(folder.iterdir()),'Choose an empty folder'
    TOOL=Path(exe).resolve(strict=True)
    model=root/'GGUF'/build[tag]['name']
    if not model.exists():model=root/build[tag]['name']
    with model.open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==build[tag]['sha256']
    body=(root/'comparison.html').read_text('utf8')
    tasks,_=json.JSONDecoder().raw_decode(body.split('const data=',1)[1])
    assert len(tasks)==64
    with server(tag,model) as (query,ready,args):
        direct(query,'Repeat the single word river.')
        with (folder/'responses.jsonl').open('xb') as f:
            for task in tasks:
                q=task['prompt']
                x=direct(query,q)
                f.write(encode(dict(id=task['id'],arm=tag,prompt_sha256=digest(q.encode()),**x)))
                f.flush()
                print(task['id'],x['finish'],flush=True)
