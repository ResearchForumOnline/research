"""Read only the jobs already recorded in this study. Export counts and individual outcomes."""
from pathlib import Path
from quantuminspire.api import Api
import json,sys,collections,hashlib,datetime
def collect():
    api=Api()
    b=api.get_backend_type(6)
    if not (b.name=='Tuna-9' and b.is_hardware): raise ValueError('Backend changed')
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(),b.name,b.status.value,api.get_queue(b.id))
    for p in sorted(Path('data').glob('*.submit.json')):
        rec=json.loads(p.read_text())
        target=p.with_name(rec['label']+'.result.json')
        if target.exists():continue
        assert hashlib.sha256(Path('circuits',rec['label']+'.cq').read_bytes()).hexdigest()==rec['sha256']
        j=api.get_job(job_id=rec['job_id'])
        print(rec['label'],j.id,j.status.value,j.queued_at,j.finished_at,flush=True)
        if j.status.value in ('failed','cancelled'):
            print(j.message[:600]);continue
        if j.status.value!='completed':continue
        results=api.get_results(job_id=j.id)
        if not results:continue
        assert j.raw_data_enabled and len(results)==1
        r=results[0]
        assert r.job_id==j.id and r.shots_requested==rec['requested']
        exported={'job':j.model_dump(mode='json',include={'id','status','algorithm_type','created_on','queued_at','finished_at','number_of_shots','raw_data_enabled'}),'result':r.model_dump(mode='json')}
        target.write_text(json.dumps(exported,separators=(',',':'))+'\n')
        print('executed',r.shots_done,'raw data',len(r.raw_data or []),'preview',str(r.results)[:110],(r.raw_data or [])[:3],collections.Counter(r.raw_data or []).most_common(3))
if __name__=='__main__':collect()
