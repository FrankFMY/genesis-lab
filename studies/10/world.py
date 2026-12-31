"""Finite models with mathematical integer bit positions in increasing spatial order."""
from pathlib import Path
import math,csv,json
from collections import Counter,defaultdict
from itertools import product,combinations
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
def write(name,items):
    items=list(items)
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=items[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(items)
def bitstring(x,n):return format(x,f'0{n}b')[::-1]
def rot(x,k,n):
    k%=n
    return ((x<<k)|(x>>(n-k)))&((1<<n)-1)
def step90(x,n):return rot(x,1,n)^rot(x,-1,n)
def evolve90(x,t,n):
    for _ in range(t):x=step90(x,n)
    return x
def step(x,f,n):
    m=(1<<n)-1;l=rot(x,1,n);r=rot(x,-1,n)
    z=0
    for j in range(8):
        if (f>>j)&1:z|=(l if j&4 else m^l)&(x if j&2 else m^x)&(r if j&1 else m^r)
    return z
def local(x,n,radius=1):
    return [sum(((x>>((i+j)%n))&1)<<(radius-j) for j in range(-radius,radius+1)) for i in range(n)]
def fit(x,y,n=8,radius=1):
    rule={}
    for i,k in enumerate(local(x,n,radius)):
        v=(y>>i)&1
        if k in rule and rule[k]!=v:return None
        rule[k]=v
    return rule
def decode(packet):
    x=packet&255;y=packet>>8
    a,b=fit(x,y),fit(y,x)
    if a is not None and b is not None or a is None and b is None:return None
    d=a if a is not None else b
    if len(d)!=8:return None
    return sum(v<<k for k,v in d.items())
def scan():
    w=8;nt=64
    # bits in different rows of this big integer evolve independently.
    # Uniform background makes the padding and the periodic wrap harmless.
    stride=w+2*(nt+2)
    n=256*stride
    one=sum(1<<(stride*j) for j in range(256))
    z0=sum(j<<(stride*j+nt+2) for j in range(256))
    mask=(1<<n)-1;mid=stride+nt+2
    hits=[]
    for f in range(256):
        z=z0;bg=0
        for t in range(1,nt+1):
            z=step(z,f,n);bg=(f>>(7*bg))&1
            q=z^(-bg&mask)
            single=(q>>stride)&((1<<stride)-1)
            if single.bit_count()!=2:continue
            u,v=[j-nt-2 for j in range(stride) if (single>>j)&1]
            if v-u<w:continue
            if q==rot(z0,u,n)^rot(z0,v,n):
                hits.append(dict(rule=f,t=t,a=u,b=v,fronts=int(u==-t and v==t),background=bg))
    write('doubling.csv',hits)
    return hits
def training():
    rows=[];records=[];hist=Counter()
    for x in range(256):
        for y in range(256):
            f=decode(x+256*y)
            if f is not None:
                records.append(dict(x=bitstring(x,8),y=bitstring(y,8),rule=f,packet=x+256*y))
                hist[f]+=1
    write('records.csv',records)
    for f in range(256):
        ns=[int(decode(x+256*step(x,f,8))==f) for x in range(256)]
        rows.append(dict(rule=f,from_noise=hist[f],from_observation=sum(ns)))
    write('learning.csv',rows)
    good=[r['packet'] for r in records if r['rule']==90]
    active={}
    for w in range(3,9):
        n=[len(set(local(x,w))) for x in range(1<<w)]
        active[w]=dict(maximum=max(n),complete=n.count(8))
    return dict(correct=good,any_valid=len(records),complete=active,diagnosable=sum(v>0 for v in hist.values()),
                counts={f:hist[f] for f in (90,165,150,105)})
if __name__=='__main__':
    a=scan();print('copies',a);print(training())
