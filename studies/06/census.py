"""Binary deterministic process functions. A is the least significant bit internally."""
from itertools import product, permutations,combinations
from functools import lru_cache
import collections as co, json, math
def bit(x,i):return (x>>i)&1
R=range(3)
X=range(8)
def local(f,x):return sum(bit(a,bit(x,i))<<i for i,a in enumerate(f))
def target(a):
    x,y,z=(bit(a,i) for i in R)
    return z*(1-y)+2*x*(1-z)+4*y*(1-x)
def table(g):
    return tuple(sum(bit(f,(a%2**i)+((a>>(i+1))<<i))<<i for i,f in enumerate(g)) for a in X)
maps=tuple(tuple(local(f,x) for x in X) for f in product(range(4),repeat=3))
def census():
    for g in product(range(16),repeat=3):
        w=table(g)
        num=tuple(sum(f[y]==a for a,y in enumerate(w)) for f in maps)
        yield w,num
def firsts(w):
    return tuple(i for i in R if len({bit(x,i) for x in w})==1)
def fixed(w):
    return any(all(bit(w[x],j)==bit(w[x^(1<<i)],j) for k,i in enumerate(p) for j in p[:k] for x in X) for p in permutations(R))
def serial(w):
    return any(all(any(all(bit(w[x],j)==bit(w[x^(1<<k)],j) for x in X if bit(x,i)==a) for j,k in permutations(set(R)-{i})) for a in (0,1)) for i in firsts(w))
@lru_cache(None)
def valid():return tuple(w for w,n in census() if max(n)==min(n)==1)
def split():
    W=valid()
    return tuple(w for w in W if serial(w)),tuple(w for w in W if not serial(w))
def hitting(w,V):
    masks=set(sum(1<<a for a in X if w[a]!=v[a]) for v in V if w!=v)
    mm=tuple(m for m in masks if not any(n!=m and (n&m)==n for n in masks))
    return min((s.bit_count(),s) for s in range(256) if all(s&b for b in mm))
if __name__=='__main__':
    W=valid();C,N=split()
    print(len(W),len(C),len(N),sum(map(fixed,C)))
    print('hitting',co.Counter(hitting(w,N)[0] for w in C),co.Counter(hitting(w,C)[0] for w in N))
    print('hitting all',co.Counter(hitting(w,W)[0] for w in C),co.Counter(hitting(w,W)[0] for w in N))
    print(co.Counter(tuple(sorted(co.Counter(w).values())) for w in N))
    print('target',list(map(target,X)))
