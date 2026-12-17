"""Run with Python 3.12, numpy 2.3.5. Pass --sdk for Qiskit and --snapshot for optional Aer."""
from pathlib import Path
import os,sys,subprocess,argparse
base=Path(__file__).resolve().parent
def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=base/"rerun")
    p.add_argument("--sdk",action="store_true")
    p.add_argument("--snapshot",action="store_true")
    args=p.parse_args()
    if args.out.resolve()==(base/"results").resolve():
        raise SystemExit("Use a separate directory so the published tables remain available for comparison.")
    env=dict(os.environ,CYCLE_RESULTS=str(args.out.resolve()),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
    args.out.mkdir(exist_ok=True,parents=True)
    studies=['wraps','quantum','synthesis','inverse','gaussian','guards','clocks','challenges','wall','plan']
    if args.sdk or args.snapshot:studies.extend(['qasm_check','marker'])
    if args.snapshot:studies.append('snapshot')
    for name in studies:
        cmd=[sys.executable,str(base/'code'/(name+'.py'))]
        if name=='plan':cmd+=['--check']
        print('Running',name,flush=True)
        subprocess.run(cmd,check=True,cwd=base,env=env)
    print('All assertions passed. Generated tables:',args.out.resolve())
if __name__=='__main__':run()

