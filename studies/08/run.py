"""Reproduce the numeric report in an unpacked working copy."""
from pathlib import Path
import hashlib,sys,subprocess,os,csv
os.chdir(Path(__file__).resolve().parent)
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
def run(*a,stdout=None):
    print("+"," ".join(a),flush=True);subprocess.run(a,check=True,stdout=stdout)
def verify():
    hashes=Path('results.sha256').read_text().splitlines()
    for line in hashes:
        h,f=line.split("  ",1)
        if hashlib.sha256(Path(f).read_bytes()).hexdigest()!=h:raise RuntimeError('output differs: '+f)
    print(len(hashes),'checksums match')
def cpp(name):
    flags=[] if os.environ.get('NO_OPENMP') or name=='forest' else ['-fopenmp']
    run(os.environ.get("CXX","g++"),'-O3','-std=c++17',*flags,name+'.cpp','-o',name)
    if name=='forest':
        with open("forest.txt","w") as f:run(str(Path(name).resolve()),stdout=f)
    else:run(str(Path(name).resolve()))
if __name__=="__main__":
    opts=set(sys.argv[1:])
    if opts-{'--check-only','--quick','--no-js','--paper','--no-hash'}:raise SystemExit('unknown option')
    if '--check-only' not in opts:
        if '--quick' not in opts:
            for name in ['forest','symmetry']:cpp(name)
        for name in ['sky','ports','decision','origin','build_lab','validate']:
            run(sys.executable,name+'.py')
        if '--no-js' not in opts:run('node','lab_test.cjs')
        if '--paper' in opts:run(sys.executable,'paper.py')
    if '--no-hash' not in opts:verify()
