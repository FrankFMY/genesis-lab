"""Finite contacts and readout. None of the transition routines read a target or score."""
from pathlib import Path
from itertools import product, permutations,combinations
from collections import Counter,defaultdict,deque
from functools import lru_cache
import random,json,csv,math
BASE=Path(__file__).resolve().parent
RDIR=BASE/'results'
RDIR.mkdir(exist_ok=True)
SEEDS=list(map(int,(BASE/'seeds.txt').read_text().split()))
def dump(name,d):(RDIR/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def load(name):return json.loads((RDIR/(name+'.json')).read_text())
def write(name,rows):
    data=list(rows)
    with (RDIR/(name+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n');w.writeheader();w.writerows(data)
def read(name):return list(csv.DictReader((RDIR/(name+'.csv')).open()))
I=tuple(range(5));PERMS=list(permutations(I));EDGES=list(combinations(I,2))
def seq(*maps):
    v=I
    for m in maps:v=tuple(m[x] for x in v)
    return v
def power(m,k):return seq(*([m]*k))
def duration(r,s,j,W=12):return seq(power(r,j-1),s,power(r,W-j))
def local(r,s):
    u=duration(r,s,2);v=duration(r,s,3)
    return u,v,seq(u,v),seq(v,u)
def signature(a):return ''.join(map(str,a))
def decode(a):return tuple(map(int,a))
def tick(h,c,r,s):
    return tuple((s if c==i else r)[x] for i,x in enumerate(h))
def run(h,word,r,s):
    for c in word:h=tick(h,c,r,s)
    return h
def pulse(i,j,W=12):return [-1]*(j-1)+[i]+[-1]*(W-j)
def burst(i,word):
    return [c for b in word for j in ((2,3)if int(b)==0 else(3,2))for c in pulse(i,j)]
def signs(code):
    t=[[0]*5 for _ in I]
    for (i,j),w in zip(EDGES,code):t[i][j]=w;t[j][i]=-w
    return t
def query(t,h,i,j):return t[h[i]][h[j]]
def ballot(t,h):return tuple(query(t,h,i,j) for i,j in combinations(range(len(h)),2))
def maps():
    v=load('witness')
    return tuple(v['r']),tuple(v['s']),v['t']
def ranks(t):return [row.count(1)for row in t]
def rankperm(t,h):return tuple(ranks(t)[x] for x in h)
def changed(t,x,y):
    return [list(z) for z in combinations(range(len(x)),2)if query(t,x,*z)!=query(t,y,*z)]
