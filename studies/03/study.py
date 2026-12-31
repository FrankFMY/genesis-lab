from agent import learner
from worlds import *
from pathlib import Path
import csv,json,sys,hashlib
POL=['close','bfs','random','target']
def sample(master,count):
    rng=random.Random(master)
    tasks=[]
    for f in FAMILIES:
        for i in range(count):
            seed,bot=rng.getrandbits(128),rng.getrandbits(128)
            for k in (2,3):
                for cap in (500,5000):
                    for p in POL:
                        tasks.append((f,i,seed,bot,k,cap,p))
    rng.shuffle(tasks)
    return tasks

def run(stage):
    count={'pilot':5,'test':120}[stage]
    key=int(Path(stage+'.seed').read_text())
    tasks=sample(key,count)
    with open(stage+'.csv','w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['family','i','world_seed','bot_seed','buttons','budget','policy','reachable','minimum','learned','spent','rounds','exact','witness','tag','status'])
        for idx,(f,i,s,b,k,cap,p) in enumerate(tasks):
            world,tag=make(f,s)
            size,minimum=counts(world,k)
            log=[] if i==0 and k==3 and cap==5000 and p=='target' else None
            model,cost,h,status=execute(learner(k,cap,p,b),world,log)
            w=witness(world,model,k)
            assert cost<=cap and len(model[0])<=minimum
            assert w is not None or len(model[0])==minimum
            assert all(y[1]>x[1] for x,y in zip(h,h[1:]))
            writer.writerow([f,i,s,b,k,cap,p,size,minimum,len(model[0]),cost,len(h),int(w is None),'-' if w is None else ''.join(map(str,w)),tag,status])
            if log is not None:
                Path(stage+'_'+f+'.json').write_text(json.dumps(dict(history=h,queries=log,model=model,truth=world)))
            if idx%1000==0:print(stage,idx,flush=True)
if __name__=='__main__':run(sys.argv[1])
