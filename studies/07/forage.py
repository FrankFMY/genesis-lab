"""Finite resource experiment. Run in its directory. No network use."""
from itertools import product
from pathlib import Path
from collections import Counter
import csv, json, math
import numpy as np
Q=12
S=4096
seed=int(Path("seed").read_text())
def save(path,rows):
    with open(path,"w",newline="",encoding="utf-8") as f:
        out=csv.DictWriter(f,fieldnames=rows[0]);out.writeheader();out.writerows(rows)

def draw(n,lo,hi,rng):
    # The outer mechanism and the examples are different arrays.
    m=rng.permuted(np.broadcast_to(np.arange(8,dtype=np.int16),(n,3,8)),axis=-1)
    K=n*Q
    marks=rng.permuted(np.broadcast_to(np.array([0,1]*4,dtype=np.int16),(K,8)),axis=-1)
    x=rng.integers(8,size=K,dtype=np.int16)
    d=rng.integers(lo,hi+1,size=K,dtype=np.int16)
    c=rng.integers(3,size=(hi,K),dtype=np.int16)
    a=np.arange(K);h=a//Q;z=x.copy()
    use=np.zeros(K,np.int16);states=[]
    for t,col in enumerate(c):
        active=d>t;use|=(1<<col)*active
        z=np.where(active,m[h,col,z],z);states.append(z)
    food=marks[a,z]
    hint=food^(rng.random(K)>=.65).astype(np.int16)
    later=rng.integers(8,size=K,dtype=np.int16)
    # An independent uniform final permutation sends the current port
    # to a uniform port. Only the image of that port is needed.
    alt=marks[a,later]
    records=(np.broadcast_to(np.arange(8,dtype=np.int16),m.shape).copy(),m.copy())
    return dict(n=n,a=a,h=h,c=c,x=x,d=d,use=use,states=np.array(states),
                food=food,hint=hint,marks=marks,alt=alt,records=records)

# Order of the genotype fields after storage mask
fields="mask key value init address combine invert limit".split()
cores=list(product(range(2),range(2),range(3),range(3),range(2),range(2)))
null=(0,0,0,0,0,0,0,0)
policies=[null]+[(mask,*p,cap) for p in cores for mask in range(1,8) for cap in (2,4,99)]
assert len(policies)==3025

def table(w,k,v,shift):
    mem=np.empty_like(w["records"][0])
    np.put_along_axis(mem,(w["records"][k]+shift)%8,w["records"][v],axis=2)
    return mem

def simulate(w,core,shift=0,fix=0):
    # Compute potential actions in one vectorized pass. The mask and
    # length gate will discard computations the agent is not allowed to use.
    k,v,init,ad,xor,inv=core
    mem=table(w,k,v,shift)
    x=w["x"];r=(x,(x+1)%8,np.zeros_like(x))[init].copy()
    match=r==x
    for t,col in enumerate(w["c"]):
        addr=(r,(r+1)%8,x)[ad]
        val=mem[w["h"],col,(addr+fix)%8]
        r=np.where(t<w["d"],r^val if xor else val,r)
        match&=r==w["states"][t]
    return w["marks"][w["a"],r]^inv,match

def allowed(w,mask,cap):
    return ((w["use"]&mask)==w["use"]) & (w["d"]<=cap)

def choose(w,batch):
    # Half-unit integer accounting. The common overhead cancels in selection.
    B=w["n"]//batch
    baseline=(w["hint"]==w["food"]).astype(np.int64)
    def sums(x):return x.reshape(B,-1).sum(axis=1)
    wins=[sums(baseline)];cost=[np.zeros(B,dtype=np.int64)]
    gates=[(mask,allowed(w,mask,cap)) for mask in range(1,8) for cap in (2,4,99)]
    fees=[12*mask.bit_count()*batch+sums(gate*w["d"]) for mask,gate in gates]
    for core in cores:
        ans,_=simulate(w,core)
        diff=(ans==w["food"])-baseline
        for (_,gate),charge in zip(gates,fees):
            wins.append(wins[0]+sums(gate*diff));cost.append(charge)
    wins=np.array(wins);cost=np.array(cost)
    rows=[]
    for price in [1,4]:
        scores=40*wins-price*cost
        for j,i in enumerate(scores.argmax(axis=0)):
            rows.append(dict(price=price,batch=j,policy=int(i),**dict(zip(fields,policies[i])),
              tied=int(np.sum(scores[:,j]==scores[i,j])),train_net=scores[i,j]/(2*batch*Q)-12))
    return rows

def replay(w,p,shift=0,fix=0):
    g=policies[p];mask=g[0]
    gate=allowed(w,mask,g[-1])
    ans,match=simulate(w,g[1:-1],shift,fix)
    return dict(guess=np.where(gate,ans,w["hint"]),trace=gate&match,on=gate,
                fee=6*mask.bit_count(),compute=.5*w["d"]*gate)

def survive(hit,fee,cost,price,over):
    groups=hit.size//(16*Q)
    charge=price*cost.reshape(groups,16,Q)
    hit=hit.reshape(groups,16,Q)
    energy=np.full(groups,72.);alive=np.ones(groups,dtype=bool)
    for k in range(16):
        energy[alive]-=price*fee;alive&=energy>=0
        for t in range(Q):
            energy[alive]-=charge[alive,k,t]+over;alive&=energy>=0
            energy[alive]+=20*hit[alive,k,t]
    return int(alive.sum())

def report(w,p,name,price=1,late=False,shift=0,fix=0):
    r=replay(w,p,shift,fix)
    food=w["alt" if late else "food"]
    hit=r["guess"]==food;cheap=w["hint"]==food
    net=hit*20-12-price*(r["compute"]+r["fee"]/Q)
    gap=(net-(cheap*20-12)).reshape(-1,Q).mean(axis=1)
    u=gap.mean();e=1.96*gap.std(ddof=1)/math.sqrt(len(gap))
    # trace counts the originally advertised path for the late intervention
    return dict(test=name,price=price,policy=p,trips=len(hit),uses=int(r["on"].sum()),
         traces=int(r["trace"].sum()),hits=int(hit.sum()),accuracy=hit.mean(),
         clue=cheap.mean(),charge=price*(r["compute"].mean()+r["fee"]/Q),net=net.mean(),
         delta=u,low=u-e,high=u+e,survive12=survive(hit,r["fee"],r["compute"],price,12),
         survive14=survive(hit,r["fee"],r["compute"],price,14)),gap,r

def main():
    a,b,c=[np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(3)]
    trained=choose(draw(16*64,1,6,a),64)
    save("selections.csv",trained)
    def mode(price):
        hist=Counter(z["policy"] for z in trained if z["price"]==price)
        print(price,hist);return min(hist,key=lambda k:(-hist[k],k))
    low=mode(1);high=mode(4)
    print("low/high",policies[low],policies[high])
    w=draw(S,1,6,b);long=draw(S,9,12,c)
    cases=[(w,0,"clue",{}),(w,low,"main",{}),(w,high,"expensive",dict(price=4)),
      (w,low,"frozen_x4",dict(price=4)),(long,low,"long",{}),(long,0,"long_clue",{}),
      (w,low,"shift",dict(shift=1)),(w,low,"rescue",dict(shift=1,fix=1)),
      (w,low,"late",dict(late=True)),(w,0,"late_clue",dict(late=True))]
    rows=[];gaps={};record={}
    for world,p,name,opts in cases:
        row,gap,data=report(world,p,name,**opts);rows.append(row);gaps[name]=gap;record[name]=data
        print(name, *(round(float(row[k]),5) for k in ['accuracy','net','delta','low','high','survive12','survive14']))
    assert np.array_equal(record['late']['guess'],record['main']['guess'])
    assert np.array_equal(record['rescue']['guess'],record['main']['guess'])
    save("outcomes.csv",rows)
    save("paired.csv",[dict(season=i,**{name:float(gap[i]) for name,gap in gaps.items()}) for i in range(S)])
    with open('example.json','w') as f:
        j=int(np.flatnonzero((w['d']==6)&(record['main']['guess']!=record['shift']['guess']))[0])
        json.dump(dict(start=int(w['x'][j]),field=w['marks'][j].tolist(),hint=int(w['hint'][j]),
              route=w['c'][:,j].tolist(),table=w['records'][1][j//Q].tolist(),states=w['states'][:,j].tolist(),
              physical_late_label=int(w['alt'][j]),example=j),f,indent=2)
if __name__=="__main__":main()
