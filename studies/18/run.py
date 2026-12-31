"""Reproduce the 28 data files from scratch, or check an existing set."""
import argparse,os,sys,subprocess,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
if not __debug__:raise SystemExit('Run without -O')
os.chdir(Path(__file__).resolve().parent)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
p=argparse.ArgumentParser(description=__doc__)
m=p.add_mutually_exclusive_group()
m.add_argument('--quick',action='store_true',help='check existing data')
m.add_argument('--data',action='store_true',help='rebuild CSV data (default)')
p.add_argument('--jobs',type=int,choices=[1,2,3],default=1,help='max concurrent compiled jobs')
p.add_argument('--pdf',action='store_true',help='also render the Russian report')
args=p.parse_args()

def run(*cmd):
    print('>',*cmd,flush=True)
    subprocess.run(cmd,check=True)
def py(s):
    run(sys.executable,s+'.py')
if not args.quick:
    Path('results').mkdir(exist_ok=True)
    for unit in ['cells','comparison','memory','extensions','budget','worlds']:py(unit)
    with tempfile.TemporaryDirectory() as d:
        def compiled(unit):
            prog=str(Path(d)/unit)
            run(os.environ.get('CXX','g++'),'-O3','-std=c++17','-Wall','-Wextra','-pedantic',
                unit+'.cpp','-o',prog)
            run(prog)
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            list(pool.map(compiled,['direct','shadow','paths','enumerate','development','conditioned']))
    py('audit_lives');py('statistics18')
py('certificate');py('verify')
if args.pdf:py('paper')
