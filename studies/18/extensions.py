"""Exploratory tests after the main protocol. All counts include the original failed draws."""
from common import F,step,save
from itertools import product,permutations
from math import factorial
from collections import Counter

def honest(g,w,initial,full):
    # A true link now carries U without inversion. The alternative is still X or its inverse.
    domain=[set(range(6))for _ in range(9)]
    def fix(q,d,h=None):
        domain[q]&=set(2*d+x for x in range(2) if h is None or h==x)
        return bool(domain[q])
    fix(0,initial)
    for h,b in [(0,0),(0,1),(1,0)]:
        for d in (range(2) if full else [initial]):
            states={step(g,w,0,x,d,b,h)for x in range(2)}
            seen=set()
            while states:
                q=states.pop()
                if q in seen:continue
                seen.add(q)
                if (b^(d&h))!=d:
                    if not fix(q,2,0):return 0
                    continue
                if not fix(q,d^1):return 0
                for x in range(2):
                    if not fix(step(g,w,q,x,d^1,b,h),2,h):return 0
                    if full:states.add(step(g,w,q,x,d,b,h))
    ways=1
    for v in domain:ways*=len(v)
    return ways

def orders():
    # q=0 blank. Singletons q=1,2,3,6. Pairs q=4,5,7,8.
    # A correct history may stop at the very first inconsistent single.
    # The pair (1,0) is impossible for a faithful live link or a passive one.
    rows=[]
    for label,asking,done in [('independent',[1,2,3,6],[4,5,7,8]),
                              ('faithful',[1,6],[2,3,4,7,8])]:
        valid=0
        alltests=[(s,0) for s in asking+done]+[(s,t)for s in done for t in asking]
        for perm in permutations(range(9)):
            if all(perm[a]>perm[b] for a,b in alltests):valid+=1
        den=factorial(9)
        assert F(valid,den)==F(factorial(len(asking))*factorial(len(done)),
                               factorial(1+len(asking)+len(done)))
        rows.append(dict(world=label,orders=den,pass_all=valid,
                         given_local=F(valid,den)))
    return rows

def census():
    hist=Counter()
    for g in range(16):
        for w in range(256):
            weak=sum(honest(g,w,d,False)for d in range(2))
            strong=sum(honest(g,w,d,True)for d in range(2))
            hist[weak,strong]+=1
            if strong:
                assert g in (6,9)and w in (90,102,153,165) and strong==96
    save('faithful',[dict(free=k,history=l,encoders=num)for (k,l),num in sorted(hist.items())])
    first=sum(k*m for (k,l),m in hist.items())
    strict=sum(l*m for (k,l),m in hist.items())
    assert strict==8*96
    print('Faithful link, free and history',first,strict)
    ranks=orders()
    for row,count in zip(ranks,[512,strict]):
        row['local']=F(count,4096*6**9)
        row['joint']=row['local']*row['given_local']
    save('orders',ranks)
    print(ranks)

def monitor_count():
    # Independent random three-output Moore machine with four states.
    # End labels are quiet, force route zero, force route one.
    # Check all 4^6 possible used transitions once each for each role assignment.
    count=0;good=0;labelled=0
    for past0,past1,alarm in permutations((1,2,3)):
        for y in product(range(4),repeat=6):
            count+=1
            edges={q:y[2*i:2*i+2] for i,q in enumerate([0,past0,past1])}
            if edges[0]!=(past0,past1):continue
            if edges[past0]!=(past0,alarm)or edges[past1]!=(alarm,past1):continue
            good+=1
            # The two alarm transitions are unconstrained.
            labelled+=16
    assert good==6
    rows=[]
    for alphabet in (2,8):
        den=3**4*4**(4*alphabet)
        num=good*4**alphabet
        rows.append(dict(symbols=alphabet,successful=num,total=den,p=F(num,den)))
    assert labelled==rows[0]['successful']
    save('monitor',rows)

def main():
    census();monitor_count()
if __name__=='__main__':main()
