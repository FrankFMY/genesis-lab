"""All 16 x 256 encoders. Count compatible completions by intersecting instruction constraints."""
from itertools import product
from collections import Counter
from common import F, put, bit, step, save, declared

BITS=range(2)
PARK=2
N=6**9

def compatible(g,w,start,strong):
    # Each allowed value is a set of (instruction, route) pairs.
    # An unvisited state still has all six possibilities.
    allowed=[set(product(range(3),BITS))for _ in range(9)]
    def force(q,a,route=None):
        allowed[q].intersection_update((a,r) for r in (BITS if route is None else [route]))
        return bool(allowed[q])
    force(0,start)
    for h,b in product(BITS,repeat=2):
        pending=set()
        for d in (BITS if strong else [start]):
            for x in BITS:
                pending.add((step(g,w,0,x,d,b,h),d))
        seen=set()
        while pending:
            q,d=pending.pop()
            if (q,d) in seen:continue
            seen.add((q,d))
            if not force(q,d^1):return 0
            for x in BITS:
                r=step(g,w,q,x,d^1,b,h)
                if not force(r,PARK,h):return 0
                if strong:pending.add((step(g,w,q,x,d,b,h),d))
    size=1
    for s in allowed:size*=len(s)
    return size

def signature(g,w):
    # Tests on a raw encoder in physical coordinates. No controller reads this label.
    a=[{bit(g,2*x+(x^d)) for x in BITS} for d in BITS]
    v=[[{bit(w,4*x+2*(x^d)+(x^r)) for x in BITS}for r in BITS] for d in BITS]
    separate=a[0].isdisjoint(a[1])
    clean=all(t[0].isdisjoint(t[1]) for t in v)
    return separate,clean

def counts():
    cells=[]
    hist=Counter()
    for g in range(16):
        for w in range(256):
            weak=sum(compatible(g,w,d,False)for d in BITS)
            strong=sum(compatible(g,w,d,True)for d in BITS)
            a,b=signature(g,w)
            hist[int(a),int(b),weak,strong]+=1
            if weak or strong:
                cells.append(dict(address=g,write=w,free=weak,all_prefixes=strong))
            assert weak==(576 if a and b else 0)
            assert strong==(64 if a and b else 0)
    save('encoders',cells)
    save('partition',[dict(separate=i,encode_response=j,free=r,all_prefixes=s,encoders=k)
                       for (i,j,r,s),k in sorted(hist.items())])
    rows=[]
    for label,den,mult in [('relative',N,1),('raw',N*4096,len(cells))]:
        for condition,key in [('free','free'),('history','all_prefixes')]:
            amount=mult*cells[0][key]
            p=F(amount,den)
            rows.append(dict(bank=label,test=condition,success=amount,all=den,prob=p,decimal=declared(p)))
    save('census',rows)
    print('All encoders:',dict(hist))
    for row in rows:print(row['bank'],row['test'],row['prob'])

if __name__=='__main__':counts()
