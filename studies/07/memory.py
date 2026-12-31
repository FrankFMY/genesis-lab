"""One life, reversible two-state device. Random search, then exact certificate."""
from pathlib import Path
import math,random,json
from itertools import product
from csv import DictWriter
seed=int(Path("memseed").read_text())
edges=[(x,x^(1<<i),i) for x in range(8) for i in range(3) if not x&(1<<i)]
def rank(vs):
    basis=[0]*8
    for v in vs:
        while v:
            p=v.bit_length()-1
            if basis[p]:v^=basis[p]
            else:basis[p]=v;break
    return sum(bool(x) for x in basis)
def ranks(w):
    pref=[[] for _ in range(8)];z=0
    for x in w:
        pref[x].append(z);z^=1<<x
    out=[]
    for x,y,_ in edges:
        vs=pref[x]+pref[y]
        out.append(rank([a^vs[0] for a in vs[1:]]) if vs else 0)
    return out
def search():
    rng=random.Random(seed)
    best=0
    for r in range(150):
        w=[x for x in range(8) for _ in range(4+(x.bit_count()%2))]
        rng.shuffle(w);v=sum(ranks(w))
        for t in range(6000):
            if v==96:return w,r,t
            i,j=rng.sample(range(36),2)
            if w[i]==w[j]:continue
            w[i],w[j]=w[j],w[i];u=sum(ranks(w))
            temp=.8*(1-t/6000)+.03
            if u>=v or rng.random()<math.exp((u-v)/temp):v=u
            else:w[i],w[j]=w[j],w[i]
            if v>best:best=v;print("best",v,r,t,flush=True)
    raise RuntimeError("no certificate")
def verify(w):
    # Direct simulation, independent of GF(2) rank calculations.
    checks=[]
    for a,b,i in edges:
        v=0
        for switch in range(1,256):
            mem=hits=0
            for x in w:
                if x==a or x==b:hits|=1<<mem
                mem^=(switch>>x)&1
            if hits==3:v+=1
        checks.append(dict(first=a,second=b,bit=i,readings=w.count(a)+w.count(b),seen_both=v))
    return checks
def main():
    w,r,t=search();print(''.join(map(str,w)),r,t)
    c=verify(w)
    assert all(v["seen_both"]==255 for v in c)
    Path("schedule.json").write_text(json.dumps(dict(word=w,restart=r,iteration=t,ranks=ranks(w),checks=c),indent=2)+"\n")
    with open("memory.csv","w",newline="") as f:
        out=DictWriter(f,fieldnames=c[0]);out.writeheader();out.writerows(c)
if __name__=="__main__":main()
