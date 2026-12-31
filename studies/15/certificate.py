"""Independent, small checks. Python standard library only. Run from anywhere."""
from collections import Counter
from itertools import combinations, product
from math import comb
from fractions import Fraction
def map_rows(sizes):
    rows=[]
    for n in sizes:
        c=len(rows)
        rows.extend(frozenset((i+c,c+(i-1)%n)) for i in range(n))
    return rows
def stats(panel,k):
    # Direct induced components with no reliance on a run formula.
    h=Counter()
    for subset in combinations(panel,k):
        cells=[(set(a),1) for a in subset]
        typ=[]
        while cells:
            x,n=cells.pop()
            while True:
                j=next((i for i,(y,v) in enumerate(cells)if x&y),None)
                if j is None:break
                y,v=cells.pop(j);x|=y;n+=v
            typ.append(-n if len(x)==n else n)
        h[tuple(sorted(typ))]+=1
    return h
def direct(m):
    a=map_rows((2*m,));b=map_rows((m,m))
    def guaranteed(panel):
        for k in range(m,0,-1):
            if any(len(set.union(set(),*s))==2*k for s in combinations(panel,k)):return k
    assert (guaranteed(a),guaranteed(b))==(m,m-1)
    for k in range(m+1):
        p,q=stats(a,k),stats(b,k)
        delta=sum(abs(p[z]-q[z])for z in p.keys()|q.keys())
        assert delta==(0 if k<m else 2**(k+1))
    print('m',m,'first informative accuracy',Fraction(1,2)+Fraction(delta,4*comb(2*m,m)))
def step(x,f):
    return tuple(int(f[5*mid+l+r]) for l,mid,r in zip(x[-1:]+x[:-1],x,x[1:]+x[:1]))
def check():
    a='012201112212222';b='011110122010222'
    for n in range(3,81):
        for f in [a,b]:
            s=(1,)+(0,)*(n-1)
            for _ in range(n):s=step(s,f)
            for _ in range(2):
                assert (s[0]==2)==(n%2==(f==b))
                s=step(s,f)
    # Check every binary start up to 12 on the first rule.
    left,right=2,1
    for n in range(1,13):
        if n>=3:
            silent=0
            for init in product(range(2),repeat=n):
                s=init
                for _ in range(2*n):
                    u=step(s,a)
                    if u==s:break
                    s=u
                assert len(set(s))==1 and s==step(s,a)
                silent+=s[0]!=2
            assert silent==right-(-1)**n
        left,right=right,left+right
    print('Both waves and unmarked starts verified.')
if __name__=='__main__':
    assert __debug__
    for m in (3,5,7):direct(m)
    check()
