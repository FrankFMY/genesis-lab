"""Stationary shares by exact integer counting. No data are read."""
from common import F,save,dec
from math import comb
from functools import lru_cache

def laws(m):
    # Store coefficients of a polynomial in base 2^bits. At most 16*m input
    # bits per complete FIFO (one X and at most 5*3 bits per episode).
    # All coefficients are nonnegative, so no multiplication can carry.
    bits=16*m+1
    @lru_cache(None)
    def two(n,w):
        return sum((comb(n,k)*w**k)<<(bits*(comb(k,2)+comb(n-k,2))) for k in range(n+1))
    @lru_cache(None)
    def row(n,mode):
        if mode=='one':return two(n,1)
        w=1 if mode=='late' else 3
        return sum(comb(n,k)*two(k,w)*two(n-k,w) for k in range(n+1))
    totals=[0]*6
    for a in range(m//2+1):
        ways=comb(m,a)*(1 if m==2*a else 2)
        def pair(mode):return row(a,mode)*row(m-a,mode)
        good=pair('one');bad=pair('late')
        for k in range(5):totals[k]+=ways*good**k*bad**(5-k)
        totals[5]+=ways*pair('weak')**4*bad
    for k,p in enumerate(totals):
        den=2**((11-k if k<5 else 15)*m)
        prob=0;inv=F(0);ar=F(0);j=0;mask=(1<<bits)-1
        while p:
            x=p&mask
            if x:
                s=5*m+2*j
                inv+=F(x*5*m*m,s)
                ar+=F(x*s,5*m*m)
                prob+=x
            p>>=bits;j+=1
        assert prob==den
        pop=F(5+k,40) if k<5 else F(3,20)
        arithmetic=ar/den
        assert arithmetic==pop+(1-pop)/m
        yield den/inv,arithmetic,pop

def stationary():
    for m in (1,2,4,8,16,32):
        stats=list(laws(m))
        for i,j,mode in [(4,0,'main'),(4,4,'redundant'),(5,4,'weak')]+[(k,1,'trade'+str(k))for k in range(5)]:
            (a,u,p),(b,v,q)=stats[i],stats[j]
            yield dict(depth=m,mode=mode,first=dec(a),second=dec(b),share=dec(a/(a+b)),
                       naive=dec(u/(u+v)),population=p/(p+q))

def paths():
    for q in (2,4,8):
        for d in (2,3,4):
            for l in range(1,9):
                paths=d**(l-1)
                hit=F(paths+q-1,d*paths+q-1)
                yield dict(symbols=q,width=d,links=l,hit=hit,future=hit+(1-hit)/q,
                           stale=F(paths,d*paths+q-1))
if __name__=='__main__':
    save('stationary',stationary());save('paths',paths())

@lru_cache(None)
def max_counts(n,limit):
    if n<=limit:return 4**n
    ways=[1]+[0]*n
    for _ in range(4):
        ways=[sum(x*y for x,y in zip(combinations(j)[:limit+1],reversed(ways[:j+1]))) for j in range(n+1)]
    return ways[-1]

@lru_cache(None)
def combinations(n):return [comb(n,j)for j in range(n+1)]

def signals():
    # Balanced link exposures. Require the largest rise over the common flat
    # response to exceed epsilon times that response. Otherwise choose fairly.
    q=4;d=3
    for length in (1,3,5):
        for n in (1,3,4,8,16,32,64,128,256,512):
            for eps in (F(0),F(1,100),F(1,20),F(1,10)):
                limit=int((1+eps*d**(length-1))*n/q)
                # Number of strings where each symbol occurs at most limit times.
                blocked=F(max_counts(n,limit),q**n)
                yield dict(links=length,exposures=n,epsilon=eps,max_count=limit,
                           blocked=dec(blocked),share=dec(1-F(d-1,d)*blocked))
if __name__=='__main__':save('sensitivity',signals())
