"""Fresh stress tests, including paired provably indistinguishable histories."""
from mixture import agent
from maplab import parity,save,BASE
from noisy import COST
import random,csv
def stream(seed,s,mode):
    rng=random.Random(seed)
    mid=rng.randrange(26)
    z=[rng.random()<.08 for _ in range(12)]
    j=rng.randrange(1,16)
    a=agent('model',COST[mid])
    q,c=next(a)
    h=[]
    for t in range(12):
        y=parity(s&q)
        if mode=='mirror_noise':y=0
        if mode=='shift':y^=parity(j&q)
        if mode=='blind_B' and c:y=0
        else:y^=z[t]
        h.append((q,c,int(y)))
        try:q,c=a.send(y)
        except StopIteration as e:return tuple(h),e.value

def run():
    with open('fresh_summary.csv') as f:
        threshold=next(float(r['q']) for r in csv.DictReader(f) if r['policy']=='model')
    rows=[['seed','mode','true','score','exact','single','wrong_single','guard_single','wrong_guard']]
    for i in range(700000,701000):
        s=random.Random(i+21000).randrange(1,16)
        for mode in ('independent','mirror_noise','blind_B','shift'):
            pair=[]
            for true in [0,s]:
                h,p=stream(i,true,mode)
                pair.append(h)
                one=min(p,1-p)<=threshold
                guard=one and any(y for _,_,y in h)
                ok=(p>.5)==bool(true)
                rows.append([i,mode,true,p,int(ok),int(one),int(one and not ok),int(guard),int(guard and not ok)])
            if mode=='mirror_noise':assert pair[0]==pair[1]
    save('pairs',rows)
    agg=[['mode','trials',*rows[0][4:]]]
    for m in ['independent','mirror_noise','blind_B','shift']:
        subset=[r for r in rows[1:] if r[1]==m]
        agg.append([m,len(subset),*[sum(r[j] for r in subset) for j in range(4,9)]])
    save('pairs_summary',agg)
    print(agg)
if __name__=='__main__':run()
