"""A toy world on a local Python pipe. No network or files are used by the child."""
from pathlib import Path
import itertools, subprocess, sys, json, random
SEED=1850092601
def world(mode):
    # Same visible interface. The environment restricts what the simulated rule reads.
    for request in sys.stdin:
        x=int(request)
        store=x if mode=='resident' else None
        print(x if mode=='assisted' else 0,flush=True)
        del x,request
        q,h=map(int,input().split())
        print(((store if mode=='resident' else h)>>q)&1,flush=True)
def experiment():
    def case(mode,cut,sequence):
        with subprocess.Popen([sys.executable,'-u',__file__,mode],text=True,stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,bufsize=1) as proc:
            answers=[]
            for x,q in sequence:
                print(x,file=proc.stdin,flush=True)
                memory=int(proc.stdout.readline())
                print(q,0 if cut else memory,file=proc.stdin,flush=True)
                answers.append(int(proc.stdout.readline()))
            proc.stdin.close()
            assert proc.wait()==0
        return answers
    trials=list(itertools.product(range(4096),range(12)))
    random.Random(SEED).shuffle(trials)
    actual=[(x>>q)&1 for x,q in trials]
    output={'trials':len(trials)}
    for cut in (False,True):
        a,b=[case(mode,cut,trials) for mode in ('resident','assisted')]
        output['cut' if cut else 'open']=dict(resident_correct=sum(x==y for x,y in zip(actual,a)),
            assisted_correct=sum(x==y for x,y in zip(actual,b)),disagreements=sum(x!=y for x,y in zip(a,b)))
    (Path(__file__).parent/'results/boundary.json').write_text(json.dumps(output,indent=2)+'\n')
    print(output)
if __name__=='__main__':
    if len(sys.argv)>1:world(sys.argv[1])
    else:experiment()
