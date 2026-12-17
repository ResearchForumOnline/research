"""Optional hardware runner for four or five prespecified jobs per provider batch.
Pin quantuminspire 4.2.0. This uses the same resource helpers as its CLI.
Only for an initialized study directory. Never run on the published data.
"""
from pathlib import Path
from quantuminspire.api import Api
from quantuminspire.managers.resource_manager import ResourceManager,ResourceOptions
from datetime import datetime,timezone
import hashlib, json, sys
from cqasm.v3x import Analyzer

def place(block):
    isolated=block in [f'i{n}' for n in range(8)]
    if not isolated and block not in ['c','d','e','p','f','r','g','h','j']:raise ValueError('Diagnostic blocks only')
    labels=[block+str(i) for i in range(5 if isolated else 4)]
    plan={**json.loads(Path('manifest.json').read_text()),**json.loads(Path('basis.json').read_text())}
    if isolated:plan=json.loads(Path('isolated.json').read_text())
    shots=1024 if isolated else 2048
    api=Api()
    proj=api.get_setting('project.name')
    if proj!='ZBA wall and direct transfer | 17 Dec 2026':raise RuntimeError('Unexpected project')
    if not all(Path('data/'+k+'.submit.json').exists() for k in ['order','a3','b3']):raise RuntimeError('Complete primary submission first')
    for label in labels:
        p=Path(f'circuits/{label}.cq')
        assert not isinstance(Analyzer().analyze_string(p.read_text()),list)
        assert plan[label]['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
        assert plan[label]['shots']==shots
        if Path(f'data/{label}.submit.json').exists(): raise RuntimeError('Already recorded '+label)
    b=api.get_backend_type(6)
    if not(b.enabled and b.is_hardware and b.name=='Tuna-9' and b.supports_raw_data and b.status.value!='offline'):raise RuntimeError('Wrong hardware or offline')
    if len(labels)>b.max_jobs_per_batch_job:raise RuntimeError('Batch too large')
    if api.get_queue(6,user_only=True).number_of_jobs_in_queue>=b.batchjobs_per_queue_limit:raise RuntimeError('Wait for space')
    manager=ResourceManager()
    files={}
    for label in labels:
        source=Path(f'circuits/{label}.cq')
        api.initialize_algorithm(label,source,b.id,shots,True)
        which=api.get_algorithm_setting(label,'id')
        options=ResourceOptions(algorithm_id=which,project_id=api.get_setting('project.id'),project_name=proj,project_description=api.get_setting('project.description'),algorithm_name=label,file_path=source)
        commit=manager._create_commit(which)
        f=manager._run_create_file_flow(options,commit.id)
        if f.content!=source.read_text():raise RuntimeError('Remote file check failed')
        files[label]=f.id
    reservation=Path(f'.quantuminspire/{block}.lock')
    with reservation.open('x') as fd:fd.write('batch creation started\n')
    batch=manager._create_batch_job(b.id)
    print('Batch',batch.id,flush=True)
    jobs={}
    for label in labels:
        j=manager._create_job(files[label],batch.id,shots,True)
        jobs[label]=j.id
        print(label,j.id,flush=True)
    reservation.write_text(json.dumps([batch.id,jobs]))
    reply=manager._enqueue_batch_job(batch.id)
    print('Enqueued',reply.id,reply.status.value,flush=True)
    if reply.id!=batch.id:raise RuntimeError('Unexpected receipt')
    for label in labels:
        rec=dict(label=label,provider='Quantum Inspire',backend=b.name,backend_type_id=b.id,is_hardware=True,requested=shots,
            submitted=datetime.now(timezone.utc).isoformat(),job_id=jobs[label],sha256=plan[label]['sha256'])
        Path('data',label+'.submit.json').write_text(json.dumps(rec,indent=2)+'\n')
if __name__=='__main__':
    if len(sys.argv)<3 or sys.argv[1]!='--submit':raise SystemExit('Supply --submit and one or more block letters to execute on a new study.')
    for block in sys.argv[2:]:place(block)
