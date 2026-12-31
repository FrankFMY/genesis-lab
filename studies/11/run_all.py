"""Reproduce the numeric bundle on Linux/macOS with C++17 and OpenMP."""
from pathlib import Path
import tempfile,sys,os,subprocess
root=Path(__file__).resolve().parent
os.chdir(root)
(root/'results').mkdir(exist_ok=True)
assert __debug__, 'run with assertions enabled'
os.environ.update(OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
os.environ.setdefault('OMP_NUM_THREADS','5')
def run(*a):
    print('>',*a,flush=True)
    subprocess.run(a,check=True)
def py(f,*args):run(sys.executable,f+'.py',*args)
if '--check' not in sys.argv:
    with tempfile.TemporaryDirectory() as loc:
        def cpp(name,*args):
            dst=str(Path(loc)/name)
            run(os.environ.get('CXX','g++'),'-O3','-std=c++17','-fopenmp',name+'.cpp','-o',dst)
            for arg in args or [None]:run(dst,*([arg] if arg is not None else []))
        for name in ['scan','serial','feedback','raw','conditional']:cpp(name)
        for name in ['forming','strong']:cpp(name,'0','1')
        for s in ['memory','sizes','theory','free','selected']:py(s)
        cpp('basin')
        jobs=[subprocess.Popen([sys.executable,*args]) for args in [['big.py','0'],['big.py','1'],['checkg.py'],['robust.py']]]
        assert [p.wait() for p in jobs]==[0]*len(jobs)
    py('machines')
    if '--data' in sys.argv:sys.exit(0)
    py('build_lab')
py('proof')
py('verify')
run('node','check_lab.cjs')
if '--pdf' in sys.argv:py('paper')
