from pathlib import Path
import subprocess,sys,os
os.chdir(Path(__file__).resolve().parent)
for f in ['maplab','optimum','shortest','robust','resource','noisy','mixture','twins']:
    subprocess.run([sys.executable,f+'.py'],check=True)
subprocess.run([sys.executable,'-m','unittest','-v'],check=True)
