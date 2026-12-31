"""Short standalone checks for Genesis 20. Does not read the archive."""
from collections import Counter
from itertools import product
from fractions import Fraction as Q
from functools import lru_cache
from math import comb

def identifiability():
    worlds={s:Counter() for s in 'KSRF'}
    for b,c,d,u in product((-1,1),repeat=4):
        for label,z,y in [('K',c,b),('S',b,b),('R',c,u),('F',d,b)]:
            worlds[label][z,b*c,y]+=1
    assert worlds['R']==worlds['F']
    for i,j in [(0,1),(1,2),(0,2)]:
        def marginal(data):
            freq=Counter()
            for row,count in data.items():freq[row[i],row[j]]+=count
            return freq
        assert marginal(worlds['K'])==marginal(worlds['R'])
    assert all(z*x==y for z,x,y in worlds['K'])
    print('All pairs match. The full F and R triples coincide.')

@lru_cache(None)
def error(n,i,j):
    # Reference experiment: two fair noise ports. Counts are the number
    # of compatible products seen at each port, -1 if incompatible.
    def lr(k):return 0 if k<0 else 2**max(0,k-1)
    if n==0:return Q(min(lr(i),lr(j)),2)
    def advance(a,b):
        if a<0:return error(n-1,-1,b)
        if a==0:return error(n-1,1,b)
        return (error(n-1,a+1,b)+error(n-1,-1,b))/2
    return min(advance(i,j),advance(j,i))
def diagnostics():
    for n in range(1,21):assert error(n,0,0)==Q(1,2**n)
    print('Optimal adaptive error checked through 20 diagnostic reads.')

def equilibrium():
    # m=1, four independent bits per port. K after saturation,
    # R always writes a fresh fair bit to a uniformly chosen cell.
    states=list(product((-1,1),repeat=4))
    rates={}
    for s in states:
        # Count agreements for R over both contexts and both independent reads.
        agree=sum(x*s[2*z+(1+x)//2]==v*s[2*z+(1+v)//2]
                  for z,x,v in product((0,1),(-1,1),(-1,1)))
        rates[s]=Q(agree,4)
    weights={s:(2+r)/r for s,r in rates.items()}
    incoming=Counter();total=sum(weights.values());chosen=0
    for s,w in weights.items():
        p=2/(2+rates[s])
        chosen+=w*p
        incoming[s]+=w*p
        for j in range(4):
            for b in (-1,1):incoming[s[:j]+(b,)+s[j+1:]]+=w*(1-p)/8
    assert weights==incoming and chosen/total==Q(17,29)
    # m=8: independent context contrasts from 16 unbiased signed reads each.
    inv=sum(Q(comb(16,i)*comb(16,j),2**32)*Q(128,128+(i-8)**2+(j-8)**2)
            for i,j in product(range(17),repeat=2))
    ans=2*inv/(1+2*inv)
    assert Q(65373383,10**8)<ans<Q(65373384,10**8)
    print('Exact allocation at memory depth 1 and 8:',Q(17,29),float(ans))

def private():
    # All empirical binary joint tables through 12 records, including constant X.
    checks=0
    for a,b,c,d in product(range(13),repeat=4):
        n=a+b+c+d
        if n>12 or n==0:continue
        mu=Q(b+d-a-c,n)
        linked=Q(0);gain=Q(0)
        for f,g in [(a,b),(c,d)]:
            if f+g:
                linked+=Q(f*f+g*g,(f+g)*n)
                gain+=Q(f+g,n)*(Q(g-f,f+g)-mu)**2
        shuffle=Q(2*(a+c)*(b+d),n*n)
        assert linked+shuffle==1+gain/2
        checks+=1
    # Given agreement, same-sign versus opposite secret weights 16:1.
    v=1-Q(15,17)**2
    a,b=Q(3,2),1+v/2
    assert a/(a+b)==Q(289,503)
    print('Linked replay verified on',checks,'count tables. Limit for private conflict:',a/(a+b))

def calibration():
    # Exploratory exact finite-table calculation. Independent, equally
    # exposed conflict and agreement addresses of the predictable colour.
    for n in (1,2,4,8,16,32,64):
        def counts(p):
            return [comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]
        a,b=counts(Q(1,2)),counts(Q(16,17))
        assert sum(a)==sum(b)==1
        for linked in (False,True):
            def rate(k):
                if linked:return 1+Q(2*k*(n-k),n*n)
                return Q(2) if 0<k<n else Q(5,4)
            r=list(map(rate,range(n+1)))
            p=sum(x*y*r[i]/(r[i]+r[j]) for i,x in enumerate(a) for j,y in enumerate(b))
            if not linked:
                assert p==Q(1,2)+Q(3,26)*(b[0]+b[-1]-a[0]-a[-1])
                original=p
            assert (p==Q(1,2) if n==1 else p>Q(1,2))
        if n==64:print('Exact calibration at depth 64, echo and linked:',float(original),float(p))

def wiring():
    passes=[]
    for f in product((-1,1),repeat=4):
        def rate(world):
            matches=0
            for z,x,x2,v,v2 in product((0,1),repeat=5):
                def out(x,v):
                    y=[x^z,z,v][world]
                    return f[2*x+y]
                matches+=out(x,v)==out(x2,v2)
            return matches
        k,s,r=map(rate,range(3))
        for mirror in (0,1):
            if (k<min(s,r) if mirror else k>max(s,r)):passes.append((f,mirror))
    assert passes==[((-1,1,1,-1),0),((1,-1,-1,1),0)]
    print('2 of 32 population readouts meet both strict preferences.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    identifiability();diagnostics();equilibrium();private();calibration();wiring()
