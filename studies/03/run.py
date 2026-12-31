import os,subprocess,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
for task in ['freeze','study pilot','analyze pilot','study test','analyze test','extra','continuous','defect','validate']:
    f,*args=task.split()
    subprocess.run([sys.executable,f+'.py',*args],check=True)
