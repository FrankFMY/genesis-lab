"""Reproduce the experiments or check the supplied results with --quick."""
import argparse,sys,os,tempfile,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('Run without -O')
os.chdir(Path(__file__).resolve().parent)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
p=argparse.ArgumentParser(description=__doc__)
m=p.add_mutually_exclusive_group()
m.add_argument('--quick',action='store_true',help='use existing tables')
m.add_argument('--data',action='store_true',help='regenerate the data (default)')
p.add_argument('--pdf',action='store_true',help='also rebuild the report')
args=p.parse_args()
def run(*a):subprocess.run(a,check=True)
def py(unit,*a):run(sys.executable,unit+'.py',*a)
if not args.quick:
    Path('results').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        for unit in ('first','pairs','option','match','active','consensus','contrast'):
            target=str(Path(d)/unit)
            print('Compiling and running',unit,flush=True)
            run(os.environ.get('CXX','g++'),'-O3','-Wall','-Wextra','-pedantic',
                '-std=c++17',unit+'.cpp','-o',target)
            run(target)
    py('contrast');py('analyze')
    py('theory')
py('certificate');py('verify')
py('audit')
if args.pdf:py('paper')
