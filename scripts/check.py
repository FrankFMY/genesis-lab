"""Integrity checks, plus compact certificates for studies 14 to 23."""
from pathlib import Path
import sys,subprocess,hashlib
from restore import base,check,safe
def run(*a):subprocess.run([sys.executable,*a],cwd=base,check=True)
if not __debug__:raise SystemExit('Run without -O')
run('scripts/restore.py')
for j in (15,16,17,18,19,20,21,22,23):
    p=base/'studies'/str(j)
    for line in (p/'SHA256SUMS').read_text().splitlines():
        h,f=line.split('  ',1)
        check(hashlib.sha256(safe(p,f).read_bytes()).hexdigest()==h,f)
    print(f'{j} | report, code, lab and data verified',flush=True)
for j in (14,15,16,17,18,19,20,21,22,23):run(f'studies/{j}/certificate.py')
for j in (15,16,17,18,19,20,21,22,23):run(f'studies/{j}/verify.py')
print('Integrity and compact certificates passed. Earlier simulations have not been rerun by this command.')
