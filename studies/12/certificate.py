"""Portable witness check. Python 3.10+ standard library only. No inputs or results required."""
from itertools import product,combinations
from collections import Counter
import math
F=5476;G=22901
A=(3,60);B=(27,36)
def block(a,b,f,n):
    value=0
    for i in range(n):
        pos=0
        for d in (-1,0,1):pos=pos*2+((a>>((i+d)%n))&1)
        pos=pos*2+((b>>i)&1)
        value|=((f>>pos)&1)<<i
    return value
def step(x,z=None):
    s,w=x
    return block(s,w if z is None else z,F,6),block(w,s,G,6)
def orbit(x):
    seen=[]
    while x not in seen:seen.append(x);x=step(x)
    return seen,seen[seen.index(x):]
def prove():
    for s,target in [(25,A),(17,B)]:
        path,cycle=orbit((s,0));assert cycle==[target]
        times=[]
        for i in range(6):
            w=(target[0]^1<<i,target[1]);p,c=orbit(w)
            assert c==[target];times.append(len(p)-1)
        assert times==[2,2,3,2,2,3]
        print('seed',s,'rest',target,'initial settling',len(path)-1,'repair times',times)
    for s in (11,19):
        # The next hidden state cannot tell which of the two states was damaged.
        assert step((s,A[1]))[1]==step((s,B[1]))[1]
        possibilities=[]
        for x,y in [(A,B),(B,A)]:
            v=(s,x[1])
            assert step(step(v))==x and step(step(v,y[1]))==y
            ok={z for z in range(64) if orbit(step(v,z))[1]==[x]}
            possibilities.append(ok)
            assert all(x[0]!=u[0] for u in frozen(v))
        assert not possibilities[0]&possibilities[1]
        assert list(map(len,possibilities))==[9,13]
        print('damaged',s,'acceptable inputs',list(map(len,possibilities)),'shared 0')
    allhist=[]
    for T,Z in (A,B):
        choices=[z for z in range(64) if block(T,z,F,6)==T]
        hist=Counter()
        for tape in product(choices,repeat=4):
            missed=0
            for i in range(6):
                s=T^(1<<i)
                for z in tape:
                    s=block(s,z,F,6)
                    if s==T:break
                else:missed+=1
            hist[missed]+=1
        print('target',T,'choices',choices,'histogram',sorted(hist.items()))
        allhist.append(hist)
    assert allhist==[{4:110,5:130,6:16},{6:1}]
    # Prove the five-site repair and why a single blind central line cannot work.
    a=(46641,18762)
    for j in range(6):
        w=(a[0]^(1<<j if j<5 else 0),a[1]);hits=[]
        for k in range(4):
            s,z=w;assert (z^a[1]) in (0,4)
            if z!=a[1]:hits.append(k)
            w=(block(s,z,5462,16),block(z,s,22643,16))
        assert w==a and hits==([[3],[2],[1],[2],[3],[]][j])
    for u,v in product((0,4),repeat=2):
        assert block(a[0]^u,a[1]^v,5462,16)==a[0]^u^v
    # Gate case: exact constraints on a shared blind tape for all scenarios.
    gate()
    universal()
def frozen(x):
    seen=[];z=x[1]
    while x not in seen:seen.append(x);x=step(x,z)
    return seen
def gate():
    f,g=42626,58499;n=16
    def rotate(x):return (x>>1)|((x&1)<<15)
    s,z=rotate(1630),rotate(36224)
    def advance(s,z):return block(s,z,f,n),block(z,s,g,n)
    for _ in range(32):s,z=advance(s,z)
    assert s&31==14
    series=[]
    for i in [None]+list(range(6,15)):
        w=(s,z) if i is None else (s^1<<i,z)
        opts=[];seen={}
        while w not in seen:
            assert w[0]&31==14
            seen[w]=len(seen)
            # all local input words yielding the exact same five cells
            opts.append({signal for signal in range(32) if block(w[0],signal,f,n)&31==14})
            w=advance(*w)
        start=seen[w];series.append((opts,start,len(opts)-start))
    def allowed(k,t):
        x,h,p=series[k];return x[t if t<h else h+(t-h)%p]
    for T in (15,0):
        best=0
        for subset in range(1,1024):
            group=[i for i in range(10) if subset>>i&1]
            if len(group)<=best:continue
            horizon=T or max(series[k][1] for k in group)+math.lcm(*(series[k][2] for k in group))
            if all(set.intersection(*(allowed(k,t) for k in group)) for t in range(horizon)):
                best=len(group)
        print('gate horizon',T or 'infinite','live 10, blind',best)
        assert best==5
def universal():
    # A radius-7 light cone has at most 15 distinct spatial sites.
    for n in (5,10,15):
        a,b=int('10001'*(n//5),2),int('01010'*(n//5),2)
        def advance(x):
            s,z=x
            return block(s,z,5462,n),block(z,s,22643,n)
        assert advance((a,b))==(a,b)
        if n==10:
            x=(1004,0)
            assert all(((x[0]|(x[0]<<n))>>j)&31!=17 for j in range(n))
            for u in range(12):
                assert x!=(a,b)
                x=advance(x)
            assert x==(a,b)
        for i in range(2*n):
            x=(a^((1<<i)&((1<<n)-1)),b^((1<<i)>>n))
            count=0
            while x!=(a,b) and count<8:
                x=advance(x);count+=1
            assert count==([4,3,2,3,4] if i<n else [5,5,2,5,5] if n==5 else [6,7,2,7,6])[i%5]
        print('period-five single-bit cases',n,2*n)
    for a,b,y in [(9,27,(45,36)),(45,36,(9,27))]:
        x=(a,b^36)
        for _ in range(2):
            s,z=x
            x=block(s,z,4537,6),block(z,s,28857,6)
        assert x==y
if __name__=='__main__':
    assert __debug__
    prove()
