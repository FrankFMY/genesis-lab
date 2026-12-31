from decision import *
from pathlib import Path
import csv,random
import numpy as np
P=json.loads(Path('draw.json').read_text())
H=P['H'];K=P['K']
def optimum(h,k,r):
    for d in range(r,h+1):
        m,t=divmod(h,d)
        if m*r+max(0,t+r-d)<=k:return d
    return h+1
def plan(h,k,addresses):
    r=len(addresses)
    d=optimum(h,k,r)
    if d>h:return []
    seq=[(t,addresses[(t-1)%d-(d-r)]) for t in range(1,h+1) if (t-1)%d>=d-r]
    assert len(seq)<=k
    return seq
def brute_gaps(h,seq,w,v):
    # sentinels. An alarm at the switch costs zero missed decisions.
    hits=[t for t,a in seq if w[a]!=v[a]]
    gaps=[j-i for i,j in zip([0]+hits,hits+[h+1])]
    return max(gaps)-1,sum(j*(j-1)//2 for j in gaps),gaps[-1]-1
def sets(w):
    other=N if serial(w) else C
    r,s=hitting(w,other)
    return [a for a in X if (s>>a)&1]
def main():
    rng=random.Random(P['audit_seed'])
    bucket=co.defaultdict(lambda:[0,0,0,0,0,0,0,0])
    tot=0
    with open('schedules.csv','w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['law_id','method','tests','addresses'])
        for idx,w in enumerate(W):
            base='C' if idx<len(C) else 'N'
            my=sets(w)
            best=plan(H,K,my)
            schedules={'tailored':best,'parity':plan(H,K,[0,3,5,6]),'random':[((i+1)*H//K,rng.randrange(8)) for i in range(K)],'fixed_free':[(i,P['fixed']) for i in range(1,H+1)],'none':[]}
            diff=tuple(sum((x!=y)<<a for a,(x,y) in enumerate(zip(w,v))) for v in W)
            for name,seq in schedules.items():
                writer.writerow([idx,name,' '.join(str(t) for t,_ in seq),''.join(str(a) for _,a in seq)])
                metrics={}
                for j,v in enumerate(W):
                    if v==w:continue
                    category='cross' if (idx<len(C))!=(j<len(C)) else 'within'
                    if category=='within' and name not in ('tailored','parity'):continue
                    mask=diff[j]
                    if mask not in metrics:metrics[mask]=brute_gaps(H,seq,w,v)
                    peak,sm,silent=metrics[mask]
                    if name=='tailored' and category=='cross':
                        assert peak<optimum(H,K,len(my))
                        tot+=H
                    u=bucket[base,category,name]
                    u[0]+=1;u[1]+=H;u[2]=max(u[2],peak);u[3]+=sm;u[4]+=silent;u[5]+=silent==H
                    u[6]+=len(seq)
    rows=[]
    for key,u in sorted(bucket.items()):
        pairs,trials,peak,sm,silent,permanent,n,_=u
        row=[*key,pairs,trials,peak,sm,round(sm/trials,7),silent,permanent,n//pairs]
        rows.append(row)
        print(*row)
    assert tot==2*len(C)*len(N)*H
    with open('monitor.csv','w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['base','change','method','pairs','histories','max_blind','sum_blind','mean_blind','silent_histories','invisible_pairs','stable_reads']);wr.writerows(rows)
if __name__=='__main__':main()
