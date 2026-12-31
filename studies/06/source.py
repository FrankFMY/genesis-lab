from scipy.stats import binom
import csv,random
from pathlib import Path
from game import causal,target
def run(kind,rng):
    # For symmetric Markov source, increments flip the stored state independently.
    def bit():
        nonlocal state
        if kind.startswith('iid'):return int(rng.random()<(0.5 if kind=='iid50' else 0.1))
        old=state;state^=int(rng.random()<.25)
        return old^state if kind=='increments' else state
    n=5000;h=120
    freq=[0,0,0]
    cost=passes=wins=0
    for _ in range(n):
        state=rng.randrange(2)
        if not kind.startswith('iid'):cost+=1
        score=0
        for t in range(h):
            while True:
                u,v,w=bit(),bit(),bit();cost+=3
                if u==v==w:continue
                i=2 if u==v else (0 if v==w else 1);break
            freq[i]+=1
            score+=causal(1<<i,2)==target(1<<i)
        wins+=score
        passes+=score>=96
    per={'iid50':4,'iid10':1/.09,'raw':3/(1-.75**2),'increments':1/.1875}[kind]
    prob=6/7 if kind=='raw' else 2/3
    return [kind,n,h,*freq,wins,round(wins/(h*n),8),passes,round(passes/n,8),round(float(binom.sf(95,h,prob)),10),cost,round(cost/(h*n),8),round(per,8)]
if __name__=='__main__':
    rng=random.Random(int(Path('sourceseed').read_text()))
    with open('sources.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['type','batches','n','A','B','C','correct','rate','false_naive','fraction','prediction','raw_cost','avg_cost','limit_cost'])
        for kind in ['iid50','iid10','raw','increments']:
            row=run(kind,rng)
            print(row);out.writerow(row)
