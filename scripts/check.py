"""Integrity checks, plus independent certificates for the two most recent studies."""
from pathlib import Path
import sys,subprocess,hashlib
from restore import base,check,safe
def run(*a):subprocess.run([sys.executable,*a],cwd=base,check=True)
if not __debug__:raise SystemExit('Run without -O')
run('scripts/restore.py')
p=base/'studies/15'
for line in (p/'SHA256SUMS').read_text().splitlines():
    h,f=line.split('  ',1)
    check(hashlib.sha256(safe(p,f).read_bytes()).hexdigest()==h,f)
print('15 | report, code, lab and data verified',flush=True)
for j in (14,15):run(f'studies/{j}/certificate.py')
run('studies/15/verify.py')
print('Integrity and compact certificates passed. Earlier simulations have not been rerun by this command.')
