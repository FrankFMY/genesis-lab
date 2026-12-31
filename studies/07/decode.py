"""Decode the observable behaviour of one reversible memory bit."""
import csv, json,random
from pathlib import Path
from itertools import product,combinations
from construct import plan,verify
from memory import seed

def edges(n):
    return [(x,x^(1<<i),i) for x in range(1<<n) for i in range(n) if not x&(1<<i)]

def law(n,v):
    tab=[0]*(1<<n)
    for k,(a,b,i) in enumerate(edges(n)):
        if v>>k&1:tab[a]|=1<<i;tab[b]|=1<<i
    return tuple(tab)
def valid(tab):
    return all((x^y)&~(tab[x]^tab[y]) for x,y in combinations(range(len(tab)),2))
def all3():
    return [t for v in range(1<<12) if valid(t:=law(3,v))]
def machine(w,A,B,b):
    s=0;ys=[]
    for x in w:
        ys.append((A,B)[s][x]);s^=b>>x&1
    return ys
def solve(rows,d):
    # Entry m is the intercept, entries 0..m-1 are the switch vector
    piv=[0]*d;rhs=[0]*d
    for v,z in rows:
        while v:
            i=v.bit_length()-1
            if not piv[i]:
                piv[i]=v;rhs[i]=z;break
            v^=piv[i];z^=rhs[i]
        else:
            if z:raise ValueError("inconsistent readout")
    if 0 in piv:raise ValueError("incomplete schedule")
    a=0
    for i in range(d):
        if rhs[i]^((piv[i]&a).bit_count()%2):a|=1<<i
    return a
def decode(n,w,ys):
    if len(w)!=len(ys):raise ValueError("length mismatch")
    m=1<<n;v=1<<m;record=[[] for _ in range(m)]
    for x,y in zip(w,ys):
        record[x].append((v,y));v^=1<<x
    A=B=s=0
    for k,(x,y,i) in enumerate(edges(n)):
        ans=solve([(a,b>>i&1) for a,b in record[x]+record[y]],m+1)
        slope=ans&((1<<m)-1);base=ans>>m
        if slope and s not in (0,slope):raise ValueError("not a common memory")
        s|=slope
        A|=base<<k;B|=(base^bool(slope))<<k
    first=law(n,A);second=law(n,B)
    if not valid(first) or not valid(second):raise ValueError("invalid table")
    return first,second,s
def main():
    checks=[]
    for n in range(1,9):
        w=plan(n)
        _,m,N,e,r=verify(n,w)
        checks.append(dict(n=n,addresses=m,length=N,edges=e,rank=r,word=w))
    Path("general.json").write_text(json.dumps(checks)+"\n")
    laws=all3();assert len(laws)==744
    w=plan(3)
    # Verify both switch phase conventions and every edge, including static patterns.
    for u,v,i in edges(3):
        patterns=set()
        for b in range(256):
            for start in range(2):
                state=start;z=0
                for x in w:
                    if x==u or x==v:z=z*2+state
                    state^=b>>x&1
                patterns.add(z)
        assert patterns==set(range(512))
    rng=random.Random(seed)
    for _ in range(5000):
        A=rng.choice(laws);B=rng.choice(laws);b=rng.randrange(256)
        assert decode(3,w,machine(w,A,B,b))==((A,B,b) if b and A!=B else (A,A,0))
    print("Schedules 1..8, all 512 patterns per edge, 5000 complete decodings OK")
if __name__=="__main__":main()
