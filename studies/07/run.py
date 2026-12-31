"""Reproduce the numeric outputs and offline page. Run in an extracted copy."""
import os,sys,subprocess,hashlib,shutil
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ["OPENBLAS_NUM_THREADS"]="1"
def run(*a,stdout=None):
    print("+"," ".join(a),flush=True)
    subprocess.run(a,check=True,stdout=stdout)
cc=os.environ.get("CXX","g++")
def compile_and_run(name,target,opts,argv,nameout):
    run(cc,"-O3","-std=c++17",*opts,name,"-o",target)
    with open(nameout,'w') as f:run(str(Path(target).resolve()),*argv,stdout=f)
def check():
    count=0
    for line in Path('results.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f"differs from saved output {name}")
        count+=1
    print(count,"matching outputs")
if __name__=="__main__":
    opts=set(sys.argv[1:])
    if opts-{"--full","--no-js","--check-only"}:raise SystemExit("use --full, --no-js or --check-only")
    if '--check-only' not in opts:
        if '--full' in opts:
            omp=[] if os.environ.get("NO_OPENMP") else ["-fopenmp"]
            compile_and_run("bound5.cpp","bound5",omp,["27"],"tree27.txt")
            with open("tree28.txt","w") as f:run(str(Path("bound5").resolve()),"28",stdout=f)
        else:print("Using supplied checks27/28 and tree27/28. Add --full to repeat the search.")
        for p in ["forage","contrast","memory","decode"]:run(sys.executable,p+".py")
        compile_and_run("memory_all.cpp","memory_all",[],[],"all.txt")
        for p in ["audit","build_lab"]:run(sys.executable,p+".py")
        if '--no-js' not in opts:run("node","lab_test.cjs")
    check()
