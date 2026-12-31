import os,subprocess,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
for task in ['freeze','experiment pilot','analyze pilot','experiment test','analyze test','followup','bounds','resources','expand','economy','check']:
    f,*args=task.split()
    subprocess.run([sys.executable,f+'.py',*args],check=True)
