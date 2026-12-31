"""Reproduce the numeric bundle using Python 3 and a C++17 compiler."""
import hashlib,sys,subprocess,shutil,os,tempfile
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
for path in ('freeze.sha256','freeze2.sha256','freeze3.sha256'):check(path)
assert subprocess.check_output([sys.executable,'draw.py']).strip()==Path('draw.json').read_bytes().strip()
os.environ.setdefault('OMP_NUM_THREADS','7')
with tempfile.TemporaryDirectory() as d:
    cxx=os.environ.get('CXX','g++')
    for n,seed,runs in [('pre',None,0),('search','mainseed',48),('gate','gateseed',64)]:
        cmd=[cxx,'-std=c++17','-O3','-ffp-contract=off',n+'.cpp','-o',d+'/'+n]
        if n!='pre' and sys.platform!='darwin' and not os.getenv('SERIAL'):cmd.append('-fopenmp')
        exe(*cmd)
        if seed:exe(d+'/'+n,Path(seed).read_text().strip(),str(runs),out=('history.csv' if n=='search' else 'gates.csv'))
        else:exe(d+'/'+n)
for n in ('analyze','shock','patterns','panel','combine','mask','scaling'):
    exe(sys.executable,n+'.py',out=n+'.txt')
exe(sys.executable,'tests.py')
if Path('numeric.sha256').exists():check('numeric.sha256');print('Numeric hashes verified.')
