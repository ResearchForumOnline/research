"""Optional online audit using the submitting Quantum Inspire account. Read-only."""
from pathlib import Path
import asyncio, json, hashlib
from compute_api_client import ApiClient, BatchJobsApi, FilesApi
from qi2_shared.client import config
from quantuminspire.api import Api

async def fetch():
    import sys
    from compute_api_client import JobsApi, BackendTypesApi
    root=Path('data')
    async with ApiClient(config()) as client:
        jobs=JobsApi(client);files=FilesApi(client);batch=BatchJobsApi(client)
        b=await BackendTypesApi(client).read_backend_type_backend_types_id_get(6)
        assert b.is_hardware and b.name=='Tuna-9'
        rows=[]
        for p in sorted(root.glob('*.submit.json')):
            record=json.loads(p.read_text())
            name=record['label']
            j=await jobs.read_job_jobs_id_get(record['job_id'])
            group=(await batch.read_batch_jobs_batch_jobs_get(id=j.batch_job_id)).items
            assert len(group)==1 and j.id in group[0].job_ids
            meta=group[0]
            assert meta.backend_type_id==b.id
            f=await files.read_file_files_id_get(j.file_id)
            assert not f.generated
            src=Path('circuits',name+'.cq').read_text()
            assert src==f.content.replace('\r\n','\n')
            rows.append(dict(label=name,job_id=j.id,batch_id=meta.id,backend_type=meta.backend_type_id,
                             backend_id=meta.backend_id,backend_name=b.name,is_hardware=b.is_hardware,
                             file_id=f.id,sha256_lf=hashlib.sha256(src.encode('ascii')).hexdigest(),
                             state=j.status.value,shots=j.number_of_shots,
                             queued=str(meta.queued_at),reserved=str(meta.reserved_at),finished=str(meta.finished_at)))
            print(name,meta.backend_type_id,meta.backend_id,j.status.value,'source OK')
        if len(rows)==85 and all(r['state']=='completed' for r in rows):
            (root/'provenance.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':asyncio.run(fetch())
