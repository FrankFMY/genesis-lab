"""Rebuild Genesis 19.0 or perform fast verification on the distributed files."""
import os,sys,subprocess,tempfile,argparse
from pathlib import Path
if not __debug__:raise SystemExit('Run without -O')
os.chdir(Path(__file__).resolve().parent)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
p=argparse.ArgumentParser(description=__doc__)
m=p.add_mutually_exclusive_group()
m.add_argument('--quick',action='store_true',help='check existing data')
m.add_argument('--data',action='store_true',help='regenerate 22 CSVs (default)')
p.add_argument('--pdf',action='store_true',help='render the Russian report as well')
args=p.parse_args()

def run(*a):subprocess.run(a,check=True)
def py(unit):run(sys.executable,unit+'.py')
if not args.quick:
    Path('results').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        for unit in ['develop','association','audit','confirm']:
            target=str(Path(d)/unit)
            print('Compiling and running',unit,flush=True)
            run(os.environ.get('CXX','g++'),'-O3','-Wall','-Wextra','-pedantic',
                '-std=c++17',unit+'.cpp','-o',target)
            run(target)
    for unit in ['physical','census','laws','summaries']:py(unit)
py('certificate')
py('verify')
if args.pdf:py('paper')
