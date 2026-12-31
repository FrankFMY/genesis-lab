"""Literal motor replay, gate checks and independent decoding of latches."""
from common import read,save,HERE
from itertools import product
from collections import Counter
import csv

def motor(code,x,z,h,b,passive,mask):
    q=0
    rel=[]
    for cue in [x,z]:
        a=code[q]
        if a>=4:break
        d=a//2
        u=cue^d
        y=(u^b) if h else (cue^passive)
        rel.append(y^u)
        unit=3**d
        assert (q//unit)%3==0
        q+=unit*(1+(cue^y^mask))
    assert code[q] in (4,5)
    route=code[q]-4
    for coin in (0,1):
        output=[v if route==h else coin for v in (0,1)]
        assert (output[0]!=output[1])==(route==h)
    return rel,route

def bodies():
    p=HERE/'bodies.csv'
    other=HERE.parent/'18/results/replay.csv'
    if other.exists():assert p.read_bytes()==other.read_bytes()
    with p.open() as f:
        return [[int(c) if c!='-' else -1 for c in r['codes']] for r in csv.DictReader(f)]

def grid():
    for idx,code in enumerate(bodies()):
        d=code[0]//2
        cases=olderrors=oldlive=matched=0
        for x,z,h,b,l,m in product(range(2),repeat=6):
            rel,route=motor(code,x,z,h,b,l,m)
            s=b if h else d^l
            t=b if h else 1^d^l
            test=m==s
            assert rel==([s,t] if test else [s])
            assert route==int(test and s==t)==int(test and h)
            cases+=1
            if l==1^d^b:
                matched+=1
                assert s==b^(1-h) and t==b
            if m==0 and h and b:
                oldlive+=1
                olderrors+=route!=h
        assert olderrors==oldlive==8
        yield dict(body=idx,first=d,physical_cases=cases,matched=matched,
                   inverted_live=oldlive,old_errors=olderrors)

def classify(a,q):
    # Profiles from the two actual first responses. 2 means D and 3 means N.
    return {(0,0):0,(1,1):1,(0,1):2,(1,0):3}[tuple(a[2*q:2*q+2])]

def next_profile(p,t):
    return t if p==2 or p==t else 2

def replay():
    raw=bodies()
    seen=set()
    for r in read('traces'):
        key=r['condition'],int(r['index'])
        assert key not in seen and key[1]%9==int(r['body'])
        seen.add(key)
        code=raw[int(r['body'])]
        d=code[0]//2
        q=updates=tests=0
        fixed={};last={}
        def latch(i,v):
            nonlocal updates
            if i in fixed:assert fixed[i]==v
            elif last.get(i)==v:fixed[i]=v
            last[i]=v
            updates+=1
        for age,sym in enumerate(r['trace'],1):
            v=int(sym,32)
            p,s,m,to=v>>4,v>>3&1,v>>2&1,v&3
            if age==1:assert p==0
            h=int(s==p)
            assert len(fixed)<12
            latch(2*q+s,m)
            # Absolute cues cancel. Verify all four choices on every episode.
            for x,z in product(range(2),repeat=2):
                rel,route=motor(code,x,z,h,p,1^d^p,m)
                assert rel[0]==s and (len(rel)==2)==(to<3)
                assert route==(h if to<3 else 0)
            if to<3:
                tests+=1
                latch(6+2*q+rel[1],to)
                q=to
        assert age==int(r['age']) and q==int(r['lock_q'])
        a=[fixed[i] for i in range(12)]
        assert ''.join(map(str,a))==r['table'] and classify(a,0)==0
        assert {classify(a,j) for j in range(3)}=={0,1,2}
        for j,t in product(range(3),range(2)):
            assert classify(a,a[6+2*j+t])==next_profile(classify(a,j),t)
            assert classify(a,a[6+2*a[6+2*j+t]+t])==t
        # Both lock state and final state work without resetting. Include skips.
        end=int(r['end_q'])
        for start in [0,q,end]:
            for p,s in product(range(2),repeat=2):
                m=a[2*start+s]
                rel,route=motor(code,0,1,int(s==p),p,1^d^p,m)
                target=classify(a,start)
                assert (len(rel)==2)==(target in (2,s))
                if len(rel)==2:
                    assert classify(a,a[6+2*start+rel[1]])==next_profile(target,p)
        yield dict(condition=key[0],index=key[1],age=age,updates=updates,extra=tests,
                   lock_profile=classify(a,q),end_profile=classify(a,end),no_reset=1)
if __name__=='__main__':
    save('motors',grid())
    save('replay',replay())
