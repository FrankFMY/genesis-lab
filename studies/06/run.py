"""Reproduce the numeric bundle from frozen seeds using Python and a C++17 compiler."""
import hashlib,sys,subprocess,os,tempfile
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def check(path):
    for line in Path(path).read_text().splitlines():
        digest,name=line.split()
        if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=digest:raise ValueError(name)
def exe(*args,out=None):
    print(*args,flush=True)
    if out:
        with open(out,'w') as w:subprocess.run(args,stdout=w,check=True)
    else:subprocess.run(args,check=True)
for path in ('lock.sha256','source.sha256','robust.sha256','quantum.sha256'):check(path)
assert subprocess.check_output([sys.executable,'draw.py']).strip()==Path('draw.json').read_bytes().strip()
for name in ['learn','monitor','game','loop','dynamics','sync','source','robust','vbc','quantum','build_lab']:
    exe(sys.executable,name+'.py')
with tempfile.TemporaryDirectory() as d:
    cxx=os.environ.get('CXX','c++')
    for n,out in [('four','four.txt'),('more','periods4.csv')]:
        exe(cxx,'-std=c++17','-O3',n+'.cpp','-o',d+'/'+n)
        exe(d+'/'+n,out=out)
exe(sys.executable,'verify4.py')
exe(sys.executable,'tests.py')
if Path('numeric.sha256').exists():check('numeric.sha256');print('Numeric hashes verified.')
