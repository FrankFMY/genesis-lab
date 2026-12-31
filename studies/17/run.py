"""Reproduce the data in a writable copy with CPython 3.12 and C++17."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

if not __debug__:
    raise SystemExit('Run without -O')
os.chdir(Path(__file__).resolve().parent)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
p=argparse.ArgumentParser(description=__doc__)
m=p.add_mutually_exclusive_group()
m.add_argument('--quick',action='store_true',help='check existing data')
m.add_argument('--data',action='store_true',help='rebuild CSV data and check, same as default')
p.add_argument('--pdf',action='store_true',help='also render the Russian report')
args=p.parse_args()


def run(*a):
    print('>',*a,flush=True)
    subprocess.run(a,check=True)


if not args.quick:
    Path('results').mkdir(exist_ok=True)
    for name in ['balanced','flow','stationary','nonlinear','repair','blind']:
        run(sys.executable,name+'.py')
    with tempfile.TemporaryDirectory() as d:
        for unit in ['trials','blind','paired']:
            exe=str(Path(d)/unit)
            run(os.environ.get('CXX','g++'),'-O3','-std=c++17',unit+'.cpp','-o',exe)
            run(exe)
    run(sys.executable,'-c','import verify;verify.main(True)')
for name in ['certificate','verify']:
    run(sys.executable,name+'.py')
if args.pdf:
    run(sys.executable,'paper.py')
