"""Conventions. Bit j represents site j, increasing from left to right."""
from pathlib import Path
import math,csv,itertools,json,collections
from functools import lru_cache
from collections import Counter,defaultdict
from itertools import product,combinations
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
def write(name,items):
    items=list(items)
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=items[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(items)
def save(name,data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def rows(name):
    with (OUT/name).open() as f:return list(csv.DictReader(f))
def bits(z,n=12):return format(z,f'0{n}b')[::-1]
def rot(x,k,n):
    k%=n
    return ((x<<k)|(x>>(n-k)))&((1<<n)-1)
def step(x,f=70,n=12):
    l=rot(x,1,n);r=rot(x,-1,n);m=(1<<n)-1;z=0
    for j in range(8):
        if (f>>j)&1:z|=(l if j&4 else m^l)&(x if j&2 else m^x)&(r if j&1 else m^r)
    return z
def put(x,i,bit,n=12):
    i%=n
    return (x&~(1<<i))|(bit<<i)
def paint(x,a,b,n=12,r=2):
    return put(put(x,-r,a,n),r,b,n)
def evolve(x,t,f=70,n=12):
    for _ in range(t):x=step(x,f,n)
    return x
def loop(x,fn):
    seen={}
    while x not in seen:
        seen[x]=len(seen);x=fn(x)
    return list(seen)[:seen[x]],list(seen)[seen[x]:]
def solve(n=12,f=70,r=2,L=3,d=8,task=0):
    M=1<<n
    F=[step(x,f,n) for x in range(M)]
    def at(x,t):
        for _ in range(t):x=F[x]
        return x
    resp=[(at(x&~1,L)&1,at(x|1,L)&1) for x in range(M)]
    allowed=[set() for _ in range(4)]
    for x in range(M):
        a,b=resp[x];allowed[2*a+b].add(x)
    # Backward pruning gives exactly the states that retain each response forever.
    for A in allowed:
        while True:
            dead={x for x in A if F[x] not in A}
            if not dead:break
            A-=dead
    AB=list(product((0,1),repeat=2))
    good={x for x in range(M) if all(at(paint(x,a,b,n,r),d) in allowed[2*a+b if not task else (2 if a^b else 1)] for a,b in AB)}
    return F,resp,allowed,good
