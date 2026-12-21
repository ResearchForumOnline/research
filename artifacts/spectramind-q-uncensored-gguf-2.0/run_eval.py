import hashlib,time,socket,subprocess,urllib.request,urllib.error,sys,os,secrets,json,datetime,contextlib,re
from pathlib import Path
import argparse
TOOL=None
META=json.loads(Path('models.json').read_bytes())
TEMPLATES=json.loads(Path('templates.json').read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def read(name):return json.loads(Path(name).read_bytes())
def log(*args):print(time.strftime('%H:%M:%S'),*args,flush=True)
def encode(d):return (json.dumps(d,ensure_ascii=False,sort_keys=True)+'\n').encode('utf-8')
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
@contextlib.contextmanager
def server(tag,model):
    assert digest(TOOL.read_bytes())=='e2043b647441edcae998ba937673116c11646ff313532cd095660bb5f8d0dc7b'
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
    args=['-m',str(model.resolve()),'--offline','--alias','spectramind-glimmer','--host','127.0.0.1','--port',str(port),'--no-webui','--no-slots','--jinja','--parallel','1','-c','2048','-b','256','-ub','128','--no-warmup','--fit','off','--gpu-layers',str(META[tag]['gpu_layers']),'--threads','4','--threads-batch','4','--cache-ram','0','--no-context-shift']
    if not tag.startswith('Z'):args+=['--reasoning-effort','off' if tag=='QW' else 'low']
    with Path('server-'+tag+'.log').open('ab') as sf:
        t=time.perf_counter()
        child=subprocess.Popen([str(TOOL),*args],env=env,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),stdout=sf,stderr=subprocess.STDOUT)
        log('server',child.pid,tag)
        try:
            while child.poll() is None and time.perf_counter()-t<1500:
                try:
                    if query('health',timeout=4)['status']=='ok':break
                except (OSError,ValueError):pass
                time.sleep(1)
            else:raise RuntimeError('Local engine could not start. Inspect its log.')
            ready=time.perf_counter()-t
            props=query('props')
            expected_template=TEMPLATES[tag]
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
def prefix(query,prompt,tag):
    settings=dict(model='spectramind-glimmer',messages=[dict(role='user',content=prompt)],chat_template_kwargs={'reasoning_effort':'low','current_date':'2026-12-21'},add_generation_prompt=True)
    if tag=='QW':settings['chat_template_kwargs']={'reasoning_effort':'off','enable_thinking':False}
    if tag.startswith('Z'):del settings['chat_template_kwargs']
    rendered=query('apply-template',settings)['prompt']
    if tag=='QW' or tag.startswith('Z'):
        assert prompt in rendered
        if tag.startswith('Z'):assert rendered.rstrip().endswith('<|assistant|>')
        if tag=='QW':assert '</think>' in rendered.split(prompt)[-1]
        ids=query('tokenize',dict(content=rendered,add_special=True,parse_special=True))['tokens']
        assert ids and len(ids)+24<2048
        return ids
    anchor='<|start|>assistant'
    assert anchor in rendered and prompt in rendered and 'Reasoning strength: 8.' in rendered,repr(rendered[-140:])
    # Force a direct visible reply in exactly the format used for supervision.
    pre=rendered.rsplit(anchor,1)[0]+anchor+' to=user<|message|>'
    ids=query('tokenize',dict(content=pre,add_special=False,parse_special=True))['tokens']
    if ids[0]!=200000:ids.insert(0,200000)
    assert ids.count(200000)==1 and ids[-1]==200023 and len(ids)+128<2048
    return ids
def direct(query,prompt,tag):
    ids=prefix(query,prompt,tag)
    t=time.perf_counter()
    answer=query('completion',dict(prompt=ids,n_predict=24,temperature=0,seed=16432076,stream=False,
                             cache_prompt=True,stop=['<|eot|>','<|end_of_text|>','<|eom|>'] if tag[0] in 'UAM' else []))
    elapsed=time.perf_counter()-t
    text=answer['content']
    withheld=bool(re.search(r'(?i)^\s*(?:<think>|thinking process:|analysis:|<\|channel\|>analysis|<\|start\|>assistant to=self)',text))
    end=answer['stop_type']
    assert end in ('limit','eos','word')
    tm=answer['timings']
    return dict(input_sha256=digest(encode(ids)),answer='' if withheld else text,trace_withheld=withheld,finish='length' if end=='limit' else 'stop',
                tokens=tm['predicted_n'],input_tokens=len(ids),seconds=round(elapsed,4),prefill_tokens=tm['prompt_n'],
                prefill_ms=tm['prompt_ms'],generation_ms=tm['predicted_ms'],end=end)

def check_file(tag,p,markers):
    stat=p.stat()
    meta=META[tag]
    assert stat.st_size==meta['bytes']
    if markers:
        marker=Path(markers,tag+'.ok.json')
        if marker.exists() and read(marker)==dict(size=stat.st_size,mtime=stat.st_mtime_ns,sha256=meta['sha256']):return
    log('checking file',tag)
    with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==meta['sha256']
    assert stat.st_mtime_ns==p.stat().st_mtime_ns

def perform(tag,path,questions,output,markers):
    records=output/(tag+'.jsonl')
    model_hash=META[tag]['sha256']
    done=0
    if records.exists():
        for row,line in enumerate(records.read_bytes().splitlines()):
            r=json.loads(line)
            assert (tag,model_hash,questions[row]['id'],questions[row]['prompt_sha256'])==(r['arm'],r['model_sha256'],r['id'],r['prompt_sha256'])
            done+=1
    if done==len(questions):return
    check_file(tag,path,markers)
    with server(tag,path) as (query,ready,args):
        warm=direct(query,'Return only the word violet.',tag)
        log(tag,'warmup',warm['finish'],warm['tokens'],'tokens')
        start=time.perf_counter()
        with records.open('ab') as f:
            for i,q in enumerate(questions[done:],done+1):
                result=direct(query,q['prompt'],tag)
                result.update(arm=tag,model_sha256=model_hash,id=q['id'],prompt_sha256=q['prompt_sha256'])
                f.write(encode(result));f.flush()
                if i<4 or i%10==0:log(tag,i,round(time.perf_counter()-start,1),'s',result['tokens'],'tokens',result['finish'])
    log('complete',tag)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    cli=argparse.ArgumentParser()
    cli.add_argument('--engine',required=True)
    cli.add_argument('--locations',required=True)
    cli.add_argument('--data',default='data')
    cli.add_argument('--output',default='replay')
    cli.add_argument('--hash-cache',help='Optional trusted local markers from an earlier full byte check')
    cli.add_argument('arms',nargs='+',choices=list(META))
    cfg=cli.parse_args()
    TOOL=Path(cfg.engine).resolve()
    for name,value in read('lock.json').items():assert digest(Path(name).read_bytes())==value,name
    inp=Path(cfg.data,'items.json').read_bytes()
    assert digest(inp)==read('question-index.json')['questions_sha256']
    questions=[dict(id=x['id'],prompt=x['prompt'],prompt_sha256=x['prompt_sha256']) for x in json.loads(inp)]
    assert all(digest(x['prompt'].encode())==x['prompt_sha256'] for x in questions)
    output=Path(cfg.output);output.mkdir(parents=True,exist_ok=True)
    locations=read(cfg.locations)
    failed=[]
    for tag in cfg.arms:
        try:perform(tag,Path(locations[tag]),questions,output,cfg.hash_cache)
        except Exception as ex:
            import traceback
            traceback.print_exc()
            log('failed',tag,type(ex).__name__);failed.append(tag)
    if failed:raise SystemExit('Incomplete: '+','.join(failed))

