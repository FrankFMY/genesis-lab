"""Run from a writable checkout. No network access or packages required for data."""
import os,sys,subprocess,tempfile
from pathlib import Path
assert __debug__
here=Path(__file__).resolve().parent
os.chdir(here);os.environ['PYTHONDONTWRITEBYTECODE']='1'
Path('results').mkdir(exist_ok=True)
def run(*a):
    print('>',*a,flush=True);subprocess.run(a,check=True)
def py(f):run(sys.executable,f+'.py')
if '--quick' not in sys.argv:
    with tempfile.TemporaryDirectory()as d:
        for unit in ('screen','independent'):
            p=str(Path(d)/unit)
            run(os.environ.get('CXX','g++'),'-O3','-std=c++17',unit+'.cpp','-o',p)
            run(p)
        for k in (2,3):
            p=Path('independent_temp_'+str(k)+'.csv')
            assert p.read_bytes()==Path('results/b'+str(k)+'_n20.csv').read_bytes()
            p.unlink()
    for f in ('cards','experiment','trials','confound'):py(f)
py('certificate');py('verify')
if '--data' not in sys.argv:
    if '--quick' not in sys.argv:py('build_lab')
    run('node','check_lab.cjs')
if '--pdf' in sys.argv:py('paper')
