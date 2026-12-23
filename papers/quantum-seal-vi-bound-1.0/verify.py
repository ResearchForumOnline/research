import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
    subprocess.run([sys.executable,'-B',str(root/'seal_check.py')],cwd=d,check=True)
    got=json.loads((Path(d)/'seal_results.json').read_text())
    if got!=json.loads((root/'expected.json').read_text()):raise ValueError('Different output')
    print('PASS: verified both endpoints with the stated reductions.')
