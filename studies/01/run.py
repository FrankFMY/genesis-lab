"""Recompute the complete study, including tests. Existing CSV files are replaced."""
import subprocess,sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
for name in ['genesis','controls','directed','stress','replication']:
    subprocess.run([sys.executable,name+'.py'],check=True)
subprocess.run([sys.executable,'-m','unittest','-v'],check=True)
