"""One-pulse dynamics, plus ordinary text input and output."""
import csv, json,random
from pathlib import Path
from functools import lru_cache
from itertools import combinations,product
from collections import Counter
from fractions import Fraction
from math import comb,factorial,prod
root=Path(__file__).resolve().parent
res=root/'results'
res.mkdir(exist_ok=True)
seeds=list(map(int,(root/'seeds.txt').read_text().split()))
def read(name):
    with (res/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def write(name,rows,keys=None):
    it=iter(rows);x=next(it)
    with (res/(name+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=keys or list(x),lineterminator='\n');w.writeheader();w.writerow(x);w.writerows(it)
def dump(name,d):(res/(name+'.json')).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def load(name):return json.loads((res/(name+'.json')).read_text())
def rule(i,b=3):return (0,)+tuple(i//b**j%b for j in range(b*(2*b-1)-1))
def num(f,b=3):return sum(u*b**i for i,u in enumerate(f[1:]))
def go(s,f):
    stride=3 if len(f)==6 else 5
    y=s[-1:]+s+s[:1]
    return tuple(f[stride*x+y[i]+y[i+2]] for i,x in enumerate(s))
def text(s):return ''.join(map(str,s))
def orbit(i,n,b=3,init=None,limit=None):
    f=rule(i,b);s=init if init is not None else (1,)+(0,)*(n-1)
    seen={};path=[]
    while s not in seen:
        if limit and len(path)>=limit:return None
        seen[s]=len(path);path.append(s);s=go(s,f)
    t=seen[s];signals=[int(x[0]==b-1)for x in path];v=signals[t]
    last=max((j for j,y in enumerate(signals) if y!=v),default=-1)
    return dict(tail=t,period=len(path)-t,output=v if last<t else -1,settle=last+1 if last<t else -1,stable=v if last<min(t,4*n) else -1,path=list(map(text,path)))
def select():
    x=read('b3_n20')
    return [random.Random(seeds[1-v]).choice([int(y['id']) for y in x if int(y['evenSignal'])==v])for v in [1,0]]
