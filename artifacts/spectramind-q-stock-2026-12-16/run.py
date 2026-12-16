"""Replay the matched test with trusted local files. Python 3.11+, no third-party packages."""
import argparse,contextlib,datetime,hashlib,json,os,re,secrets,socket,struct,subprocess,time
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from pathlib import Path
from items import items,digest
MODELS={
 'stock':[('Qwen4-35B-A3B-UD-IQ3_S-00001-of-00002.gguf','f90fbe8b2910dab37fb5302320f68282c760370834011f3b914f07641f02380b'),
 ('Qwen4-35B-A3B-UD-IQ3_S-00002-of-00002.gguf','419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4')],
 'q':[('SpectraMind-Q-UD-IQ3_S.gguf','714ef140c7618cd8f988097fbd2ae4923b097adafb98f8b7efe57eca7418d1a2')]}
TEMPLATES={'stock':'50383841da44f207c2963a785171af043576cd160e905140878537cf72dd4e78','q':'ae035b290765e6bc1a1a988bcf9a9652a5ed8520e877dbef3af283197f9d7ce6'}
ARMS={'QQ':('q','q'),'QS':('q','stock'),'SS':('stock','stock'),'SQ':('stock','q')}
FLAGS=['--alias','trial','--host','127.0.0.1','--no-webui','--no-slots','--jinja','--parallel','1','-c','2048','-b','256','-ub','128','--no-warmup','--fit','off','--gpu-layers','12','--threads','4','--threads-batch','4','--reasoning-effort','off','--cache-ram','0','--no-context-shift']
PAYLOAD={'model':'trial','stream':False,'temperature':0,'seed':16432076,'max_tokens':128,'cache_prompt':False,'chat_template_kwargs':{'reasoning_effort':'off','enable_thinking':False}}
def sha(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def template(file):
    with file.open('rb') as f:
        def number(t):return struct.unpack('<'+t,f.read(struct.calcsize('<'+t)))[0]
        def string():
            n=number('Q')
            assert n<20000000
            return f.read(n)
        def skip(t,n=1):
            if t==8:
                for _ in range(n):f.seek(number('Q'),1)
            elif t==9:
                subtype=number('I');count=number('Q')
                assert subtype!=9 and count<=2000000
                skip(subtype,count)
            else:f.seek(n*{0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}[t],1)
        assert f.read(4)==b'GGUF' and number('I')==3
        number('Q')
        for _ in range(number('Q')):
            k=string();kind=number('I')
            if k==b'tokenizer.chat_template':
                assert kind==8
                return string()
            skip(kind)
    raise ValueError('No embedded template')
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):return None
@contextlib.contextmanager
def server(exe,model,tpl,log):
    with socket.socket()as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    token=secrets.token_urlsafe(32)
    env={k:v for k,v in os.environ.items()if k.upper() in ('SYSTEMROOT','WINDIR','PATH','HOME','SYSTEMDRIVE','TMP','TEMP','APPDATA','USERPROFILE','LOCALAPPDATA','LANG','LD_LIBRARY_PATH')}
    env['LLAMA_API_KEY']=token
    opener=build_opener(ProxyHandler({}),NoRedirect())
    def ask(body=None,timeout=350):
        path='health'if body is None else 'v1/chat/completions'
        request=Request(f'http://127.0.0.1:{port}/{path}',headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'},data=None if body is None else json.dumps(body).encode())
        with opener.open(request,timeout=timeout)as resp:return json.load(resp)
    args=[str(exe),'-m',str(model),'--port',str(port),'--chat-template-file',str(tpl),*FLAGS]
    with log.open('ab')as logstream:
        p=subprocess.Popen(args,stdout=logstream,stderr=subprocess.STDOUT,env=env,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            deadline=time.monotonic()+1200
            while p.poll() is None and time.monotonic()<deadline:
                try:
                    if ask(timeout=4).get('status')=='ok':break
                except (OSError,ValueError):pass
                time.sleep(1)
            else:raise RuntimeError('Could not start local engine. Inspect the local log.')
            yield ask
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=20)
                except subprocess.TimeoutExpired:p.kill();p.wait()
def encode(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n').encode('utf8')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def trial(ask,prompt):
    t=time.perf_counter()
    result=ask(dict(PAYLOAD,messages=[{'role':'user','content':prompt}]))
    elapsed=time.perf_counter()-t
    choice=result['choices'][0];message=choice['message']
    assert not message.get('tool_calls') and choice['finish_reason'] in ('stop','length')
    text=message.get('content') or ''
    withheld=bool(re.search(r'(?i)^\s*(?:<think>|thinking process:|analysis:|<\|channel\|>analysis)',text))
    usage=result['usage']
    return dict(answer='' if withheld else text,trace_withheld=withheld,finish=choice['finish_reason'],tokens=usage['completion_tokens'],input_tokens=usage['prompt_tokens'],seconds=round(elapsed,4))
def main():
    assert __debug__
    p=argparse.ArgumentParser()
    for k in ['exe','stock','q','gsm','out']:p.add_argument(k,type=Path)
    p.add_argument('--arms',nargs='+',choices=list(ARMS),default=list(ARMS))
    a=p.parse_args();cases=items(a.gsm.read_bytes())
    root=a.out.resolve();root.mkdir(exist_ok=True,parents=True)
    files={'q':a.q.resolve(),'stock':a.stock.resolve()/MODELS['stock'][0][0]}
    for m,file in files.items():
        assert file.name==MODELS[m][0][0]
        b=template(file);assert digest(b)==TEMPLATES[m]
        (root/(m+'.jinja')).write_bytes(b)
    spec={'flags':FLAGS,'request':PAYLOAD,'templates':TEMPLATES,'weights':MODELS,'order':[x['prompt_sha256']for x in cases]}
    config=root/'settings.json'
    if config.exists():assert encode(spec)==config.read_bytes()
    else:config.write_bytes(encode(spec))
    for m in dict.fromkeys(ARMS[arm][0]for arm in a.arms):
        for name,h in MODELS[m]:
            f=files[m].with_name(name)
            print(utc(),'hashing',name,flush=True)
            assert sha(f)==h,name
    for arm in a.arms:
        m,t=ARMS[arm];path=root/(arm+'.jsonl')
        prev=[json.loads(x)for x in path.read_bytes().splitlines()] if path.exists()else []
        assert [(x['arm'],x['id'],x['prompt_sha256']) for x in prev]==[(arm,x['id'],x['prompt_sha256'])for x in cases[:len(prev)]]
        if len(prev)==len(cases):continue
        print(utc(),'loading',arm,flush=True)
        with server(a.exe.resolve(),files[m],root/(t+'.jinja'),root/(arm+'.log')) as ask:
            trial(ask,'Repeat the single word river.')
            for i,item in enumerate(cases[len(prev):],len(prev)+1):
                row=dict(arm=arm,id=item['id'],prompt_sha256=item['prompt_sha256'],**trial(ask,item['prompt']))
                with path.open('ab')as f:f.write(encode(row))
                print(utc(),arm,i,item['id'],row['tokens'],row['seconds'],flush=True)
if __name__=='__main__':main()
