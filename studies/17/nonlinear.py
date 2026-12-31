"""Extreme threshold tests for all odd monotone responses at fixed memory size."""
from collections import Counter
from math import comb
from common import F, codes, save


def matrix(m):
    # The input sums are integers. The two binomial distributions are conditional
    # on the very same table. Both coding orientations give the same total matrix.
    def counts(k):
        return [(2*i-m,comb(m,i)*k**i*(4-k)**(m-i)) for i in range(m+1)]
    joint=Counter()
    for f in range(16):
        t=codes(f)
        dist_a=counts(2*sum(v==1 for v in (t[0],t[3])))
        dist_b=counts(t.count(1))
        for a,p in dist_a:
            for b,q in dist_b:
                joint[a,b]+=p*q
    assert sum(joint.values())==16*4**(2*m)
    return joint


def corners(m):
    h=matrix(m)
    # P - 1/2 = E[(R(a)+R(b))*S((a-b)/2)] / 4.
    # An odd nondecreasing function on these grids is a nonnegative combination
    # of odd threshold functions plus the zero function.
    # Store coefficients first, then take 2-D suffix sums.
    a=[[0]*(m+2) for _ in range(m+2)]
    def sign(v):return (v>0)-(v<0)
    for (x,y),k in h.items():
        for u in (x,y):
            a[abs(u)][abs(x-y)//2]+=k*sign(u)*sign(x-y)
    for i in range(m,0,-1):
        for j in range(m,0,-1):
            a[i][j]+=a[i+1][j]+a[i][j+1]-a[i+1][j+1]
    return {(i,j):F(a[i][j],64*4**(2*m)) for i in range(1 if m%2 else 2,m+1,2)
            for j in range(1,m+1)}


if __name__=='__main__':
    rows=[]
    for m in range(1,65):
        q=corners(m)
        first=min(q,key=q.get)
        best=max(q,key=q.get)
        total=sum(v*F(1 if m%2 and i==1 else 2,m*m) for (i,j),v in q.items())
        assert total==F(m-1,32*m)
        rows.append(dict(memory=m,pairs=len(q),negative=sum(v<0 for v in q.values()),
                         zero=sum(v==0 for v in q.values()),positive=sum(v>0 for v in q.values()),
                         min_p=F(1,2)+q[first],min_i=first[0],min_j=first[1],
                         max_p=F(1,2)+q[best],max_i=best[0],max_j=best[1]))
        if m==4:
            save("thresholds",[dict(i=i,j=j,p_self=F(1,2)+v)for (i,j),v in q.items()])
    save("nonlinear",rows)
    print('Threshold pairs by sign',[(k,sum(x[k] for x in rows)) for k in ['negative','zero','positive']])
