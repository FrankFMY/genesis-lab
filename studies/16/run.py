"""Run from a writable checkout. No network access or packages required for data."""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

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
    with tempfile.TemporaryDirectory() as d:
        exe=str(Path(d)/'genesis16')
        run(os.environ.get('CXX','g++'),'-O3','-std=c++17','census.cpp','-o',exe)
        run(exe)
    for name in ['classify','frontier','interventions','replay','actuator','panels','walk','trials']:
        run(sys.executable,name+'.py')
for name in ['certificate','verify']:
    run(sys.executable,name+'.py')
if args.pdf:
    run(sys.executable,'paper.py')
