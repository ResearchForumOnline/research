"""Submit only approved .cq files to the Tuna-9 hardware. Run in a fresh directory, never in an existing project."""
import argparse, json, hashlib, time
from pathlib import Path
from datetime import datetime,timezone
from quantuminspire.api import Api
from cqasm.v3x import Analyzer

def submit(label,shots):
    path=Path('circuits')/(label+'.cq')
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    parsed=Analyzer().analyze_string(path.read_text())
    if isinstance(parsed,list): raise ValueError(parsed)
    record=Path('data')/(label+'.submit.json')
    if record.exists(): raise FileExistsError('Already submitted '+label)
    if label!='order':
        plan=json.loads(Path('manifest.json').read_text())[label]
        if plan['sha256']!=digest or plan['shots']!=shots:raise ValueError('Circuit or budget mismatch')
    if not 0<shots<=8192: raise ValueError('Shot budget')
    api=Api()
    b=api.get_backend_type(6)
    if not(b.enabled and b.is_hardware and b.name=='Tuna-9' and b.supports_raw_data and b.status.value!='offline'):raise RuntimeError('Tuna-9 unavailable')
    count=api.get_queue(b.id,user_only=True).number_of_jobs_in_queue
    print('Tuna-9',b.status.value,'my queue',count,'all queued',api.get_queue(b.id).number_of_jobs_in_queue,flush=True)
    if count>=b.batchjobs_per_queue_limit:raise RuntimeError('Wait for queue')
    name='ZBA wall and direct transfer | 17 Dec 2026'
    if not Path('.quantuminspire/config.json').exists():
        api.initialize_project(name,'Matched two-qubit circuits on the four edges of the Tuna-9 perimeter. Zero Boundary Algebra transfer study.')
    if api.get_setting('project.name')!=name:raise RuntimeError('Unexpected project')
    job=api.execute_algorithm(file_path=path,backend_type_id=b.id,num_shots=shots,store_raw_data=True,algorithm_name=label,persist=True)
    record.write_text(json.dumps(dict(label=label,provider="Quantum Inspire",backend=b.name,backend_type_id=b.id,is_hardware=b.is_hardware,requested=shots,submitted=datetime.now(timezone.utc).isoformat(),job_id=job.job_id,sha256=digest), indent=2)+'\n')
    print('Queued',label,job.job_id,flush=True)
if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('names',nargs='+')
    arg.add_argument('--shots',type=int,default=4096)
    arg.add_argument('--submit',action='store_true')
    a=arg.parse_args()
    if not a.submit:raise SystemExit('No hardware contacted. Use --submit only to launch a new study.')
    for name in a.names:submit(name,a.shots)
