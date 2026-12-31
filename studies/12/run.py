"""Recompute the original counts with deterministic per-batch random streams."""
import os,sys,subprocess,tempfile
from pathlib import Path
assert __debug__
os.chdir(Path(__file__).parent)
Path('results').mkdir(exist_ok=True)
os.environ.update(OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
os.environ.setdefault('OMP_NUM_THREADS','6')
def run(*a):
    print('>',*a,flush=True)
    subprocess.run(a,check=True)
def py(f):run(sys.executable,f+'.py')
def cpp(f,*args):
    out=str(Path(td)/f)
    run(os.environ.get('CXX','g++'),'-O3','-march=native','-std=c++17','-fopenmp','-ffp-contract=off',f+'.cpp','-o',out)
    for ar in args or [()]:run(out,*map(str,ar))
if '--check' not in sys.argv:
    with tempfile.TemporaryDirectory() as td:
        cpp('search',(408607172,200,'A0'),(3131041003,200,'A1'))
        cpp('outside',(2332009657,500,'C0'),(3889019438,500,'C1'))
        cpp('guard',(0,500,'G0'),(1,500,'G1'))
        cpp('goals',(5,2958355781,200),(6,1139784143,200),(8,2772992959,200))
        cpp('exact',(4,),(5,),(6,))
        for name in ['independent','blind','periodic','probability']:cpp(name)
    for name in ['challenges','tile','shield','forever','gate','forks','agency','hazard','bounds','overlaps','repeat','robust']:
        py(name)
    if '--data' in sys.argv:sys.exit(0)
    py('build_lab')
py('certificate')
py('verify')
run('node','check_lab.cjs')
if '--pdf' in sys.argv:py('paper')
