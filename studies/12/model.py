"""Common scalar interface. Cells run left to right with the origin at the least significant bit."""
import csv, json, itertools, math
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product,combinations
from functools import lru_cache
R=Path(__file__).parent/'results'
R.mkdir(exist_ok=True)
def write(name,data):
    data=list(data)
    with (R/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n');w.writeheader();w.writerows(data)
def read(name,nums=True):
    with (R/name).open() as f:
        a=list(csv.DictReader(f));return [{k:int(v) for k,v in r.items()} for r in a] if nums else a
def save(name,data):(R/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def load(name):return json.loads((R/name).read_text())
def bits(z,n=16):return format(z,f'0{n}b')[::-1]
def rot(z,k,n=16):return ((z<<(k%n))|(z>>(n-k%n)))&((1<<n)-1)
def shape(x,p=0,n=16):return rot(x[0],-p,n)&31
def layer(a,b,f,n=16):
    l=rot(a,1,n);r=rot(a,-1,n)
    # truth table, evaluated in parallel over a circular bit string
    out=0
    for j in range(16):
        if f>>j&1:
            out|=(l if j&8 else ~l)&(a if j&4 else ~a)&(r if j&2 else ~r)&(b if j&1 else ~b)
    return out&((1<<n)-1)
def direct(x,f,g,n=16,zrep=None,srep=None):
    def upd(a,b,w):
        o=0
        for j in range(n):
            key=sum((a>>((i+j)%n)&1)*k for i,k in [(-1,8),(0,4),(1,2)])+(b>>j&1)
            o|=(w>>key&1)<<j
        return o
    s,z=x;return upd(s,z if zrep is None else zrep,f),upd(z,s if srep is None else srep,g)
def go(x,f,g,n=16,zrep=None,srep=None):
    s,z=x;return layer(s,z if zrep is None else zrep,f,n),layer(z,s if srep is None else srep,g,n)
def history(x,step,t):
    a=[x]
    for _ in range(t):a.append(step(a[-1]))
    return a
def canon(r):
    return rot(r['s'],-r['p']),rot(r['z'],-r['p'])
def orbit(x,step,lim=8192):
    seen={};out=[]
    while x not in seen:
        if len(out)==lim:return out,[],None
        seen[x]=len(out);out.append(x);x=step(x)
    return out[:seen[x]],out[seen[x]:],seen[x]
def perturb(x,m):return (x[0]^m,x[1])
def source():
    return [dict(a=i,**r) for i in [0,1] for r in read(f'A{i}.csv') if r['sign']==1]
def code(r):return '-'.join(str(r[k]) for k in ('a','batch','trial','p'))
