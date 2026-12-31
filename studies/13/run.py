"""Reproduce the deterministic simulations. Use --check to keep the released tables."""
import os,subprocess,sys,tempfile
from pathlib import Path
assert __debug__
os.chdir(Path(__file__).parent);Path('results').mkdir(exist_ok=True)
os.environ.update(PYTHONDONTWRITEBYTECODE='1')
os.environ.setdefault('OMP_NUM_THREADS','7')
def run(*a):
    print('>',*a,flush=True)
    subprocess.run(a,check=True)
def py(f):run(sys.executable,f+'.py')
def cpp(f,*args):
    out=str(Path(td)/f)
    run(os.environ.get('CXX','g++'),'-O3','-march=native','-std=c++17','-fopenmp',f+'.cpp','-o',out)
    for ar in args or [()]:run(out,*map(str,ar))
if '--check' not in sys.argv:
    with tempfile.TemporaryDirectory() as td:
        cpp('primary',(6,142073957,500,'A0'),(6,1135971110,500,'A1'))
        cpp('exact',(3,),(4,))
        cpp('exchange')
        cpp('random5',(313401176,500,'D0'),(3542643696,500,'D1'),(2821276580,1000,'J0'),(1415420685,1000,'J1'))
        cpp('tree')
        cpp('count2')
    for f in ('audit','dual','identity','follow','joint','schedule','details','holdout','perturb'):py(f)
    if '--data' in sys.argv:sys.exit(0)
    py('build_lab')
py('certificate');py('verify')
run('node','check_lab.cjs')
if '--pdf' in sys.argv:py('paper')
