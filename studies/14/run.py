"""Reproduce the deterministic protocols, verify results and rebuild the offline lab."""
import os,subprocess,sys
from pathlib import Path
assert __debug__
os.chdir(Path(__file__).resolve().parent)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
def run(*a):
    print('>',*a,flush=True)
    subprocess.run(a,check=True)
def py(f):run(sys.executable,f+'.py')
if '--check' not in sys.argv:
    for x in ('enumerate_laws','race','matched','routes','memory','closed','coupled','random_order','drift','audit','options'):py(x)
    if '--data' in sys.argv:sys.exit(0)
    py('build_lab')
py('certificate');py('verify')
run('node','check_lab.cjs')
if '--pdf' in sys.argv:py('paper')
