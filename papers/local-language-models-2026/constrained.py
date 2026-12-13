"""Generate the fixed probe, or optionally run the pinned offline Qwen3 GGUF."""
import argparse, csv, hashlib, io, json, os, pathlib, shutil, socket, subprocess, time, urllib.request
from pathlib import Path
D=Path(__file__).resolve().parent
WEIGHTS="1d43348dc10a4b97ec733cc435e398393cd235f7f6088b0cced2382ed8c9b1b7"
SYS="You are checking a fictional work log. Apply the stated rule exactly. Choose the matching response. Output only the single letter A or B."
def generate():
    for i,thing in enumerate(['report','chart','invoice','map','catalogue','schedule']):
        code=['K41','J82','S64','H73','V26','F95'][i]
        other=code[:-1]+str((int(code[-1])+1)%10)
        n=[4,9,12,15,20,31][i]
        conditions=[
        ('status','Mark the '+thing+' complete only when its status is finished. Otherwise leave it pending.',
         'Status: {}.',('queued','finished'),('leave pending','mark complete')),
        ('identity','Accept the '+thing+' only if the returned ID exactly matches '+code+'. Otherwise reject it.',
         'Returned ID: {}.',(other,code),('reject','accept')),
        ('threshold','Release the '+thing+' when at least '+str(n)+' checks have passed. Otherwise hold it.',
         'Number of passed checks: {}.',(str(n-1),str(n)),('hold','release')),
        ('conjunction','Approve the '+thing+' if both the review and the format check passed. Otherwise defer it.',
         'Review: passed. Format check: {}.',('failed','passed'),('defer','approve'))]
        for j,(family,rule,context,signal,action) in enumerate(conditions):
            for s in (0,1):
                for o in (0,1):
                    state=s^((i+j)%2)
                    order=o^(i%2)
                    task=rule+'\n'+context.format(signal[state])+'\nA. '+action[order]+'\nB. '+action[1-order]+'\nAnswer with one letter.'
                    prompt='<|im_start|>system\n'+SYS+'<|im_end|>\n<|im_start|>user\n'+task+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
                    yield dict(item=f'{family}-{i+1}',family=family,state=state,order=order,expected='AB'[state^order],prompt=prompt)
def check_order(rows):
    assert len(rows)==96
    assert len({r['prompt'] for r in rows})==96
    for i in range(0,len(rows),4):
        a=rows[i:i+4]
        assert len(set(r['item'] for r in a))==1
        assert {(r['state'],r['order']) for r in a}=={(0,0),(1,0),(0,1),(1,1)}
        assert sum(r['expected']=='A' for r in a)==2
def encode(rows):
    buf=io.StringIO(newline='')
    wr=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    wr.writeheader()
    wr.writerows(rows)
    return buf.getvalue().encode()
def filehash(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(engine,weights,target,rows):
    if target.exists():raise FileExistsError(target)
    if filehash(weights)!=WEIGHTS:raise ValueError('Choose the archived OpenZero Qwen3 1.7B Q4_K_M GGUF.')
    with socket.socket(socket.AF_INET) as sock:
        sock.bind(('127.0.0.1',0))
        port=str(sock.getsockname()[1])
    args=[str(engine),'-m',str(weights),'--host','127.0.0.1','--port',port,'--offline','--no-webui','--device','none','-ngl','0','--fit','off','-c','2048','-np','1','-t','4','-tb','4','--no-cache-prompt','--no-warmup']
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def request(path,payload=None):
        url='http://127.0.0.1:'+port+'/'+path
        req=urllib.request.Request(url,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
        with opener.open(req,timeout=90) as f:return json.load(f)
    with open(target.with_suffix('.log'),'x',encoding='utf-8') as log:
        proc=subprocess.Popen(args,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(180):
                if proc.poll() is not None:raise RuntimeError('Local engine exited, see log')
                try:
                    if request('health')['status']=='ok':break
                except OSError:pass
                time.sleep(.3)
            else:raise TimeoutError('Engine did not become ready')
            with open(target,'x',encoding='utf-8',newline='') as f:
                fields=['item','family','state','order','expected','output','tokens','limit']
                wr=csv.DictWriter(f,fields,lineterminator='\n')
                wr.writeheader()
                for i,row in enumerate(rows,1):
                    data=request('completion',{'grammar':'root ::= "A" | "B"','prompt':row['prompt'],'n_predict':8,'temperature':0,'seed':913729,'cache_prompt':False,'stream':False})
                    out={k:row[k] for k in fields[:5]}
                    out.update(output=data['content'],tokens=data['tokens_predicted'],limit=int(data.get('stop_type')=='limit' or data.get('stopped_limit',False)))
                    wr.writerow(out)
                    f.flush()
                    if i%12==0:print(i,'of',len(rows),flush=True)
        finally:
            if proc.poll() is None:proc.terminate()
            proc.wait(timeout=20)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--engine',type=Path)
    ap.add_argument('--weights',type=Path)
    ap.add_argument('--out',type=Path,default=Path('replication.csv'))
    ap.add_argument('--write-suite',type=Path)
    args=ap.parse_args()
    rows=list(generate())
    check_order(rows)
    b=encode(rows)
    print('Suite SHA-256',hashlib.sha256(b).hexdigest(),flush=True)
    if args.write_suite:
        with args.write_suite.open('xb') as f:f.write(b)
    if args.engine and args.weights:run(args.engine,args.weights,args.out,rows)
