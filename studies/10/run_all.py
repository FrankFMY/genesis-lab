"""Reproduce the numeric experiment and cross-check its outputs. Run in an extracted folder."""
from pathlib import Path
import sys,subprocess,os,tempfile,argparse
p=Path(__file__).resolve().parent
def run(*a):
    print('+',' '.join(map(str,a)),flush=True)
    subprocess.run(a,check=True,cwd=p)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--check',action='store_true',help='Use existing data and run the cross-checks only')
    args.add_argument('--pdf',action='store_true',help='Also typeset the report, requires PLEX_DIR')
    a=args.parse_args()
    os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    if not a.check:
        for s in ['reproduce','memory','coupled','build_lab']:run(sys.executable,s+'.py')
    for s in ['audit_small','audit_memory']:run(sys.executable,s+'.py')
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'audit-g10'
        run(os.getenv('CXX','g++'),'-O3','-Wall','-std=c++17','audit.cpp','-o',exe)
        run(exe)
    run('node','check_lab.cjs')
    if a.pdf:run(sys.executable,'paper.py')
    print('Checks passed.')
