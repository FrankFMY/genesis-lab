"""Vectorized exhaustive check of rule 70 and a random extension to longer rings."""
from model import *
import numpy as np
def count(n):
    x=np.arange(1<<n,dtype=np.int32);m=(1<<n)-1
    L=((x<<1)|(x>>(n-1)))&m;R=(x>>1)|((x&1)<<(n-1))
    F=(x&~R)|(~L&~x&R)
    F2=F[F];F3=F[F2];F4=F2[F2];F8=F4[F4];F16=F8[F8];W=F16[F16]
    resp=(F3[x&~1]&1)*2+(F3[x|1]&1)
    ok=resp==resp[F];cur=F
    for _ in range(n):
        ok&=ok[cur];cur=cur[cur]
    valid=np.ones(m+1,dtype=bool)
    for a,b in product([0,1],repeat=2):
        z=F8[paint(x,a,b,n)];valid&=ok[z]&(resp[z]==2*a+b)
    allpos=valid.copy();u=x
    for i in range(1,n):u=L[u];allpos|=valid[u]
    v=valid[W];w=allpos[W]
    return dict(n=n,seeds=m+1,cold=int(valid.sum()),warm=int(v.sum()),formed=int((v&~valid).sum()),lost=int((valid&~v).sum()),any_cold=int(allpos.sum()),any_warm=int(w.sum()),absent_appeared=int((w&~allpos).sum()),warm_period2=int((F2[W]==W).sum()))
def large(n,B=50000):
    rng=np.random.default_rng(3295791716+n)
    x=rng.integers(0,2**n,size=B,dtype=np.uint64)
    def f(x):
        L=((x<<1)|(x>>(n-1)))&np.uint64((1<<n)-1);R=(x>>1)|((x&1)<<(n-1))
        return (x&~R)|(~L&~x&R)
    def power(x,t):
        for i in range(t):x=f(x)
        return x
    # Compare all subsequent delays until a certified two-cycle. Any unresolved cases logged.
    def test(x):
        ok=np.ones(len(x),bool);unknown=np.zeros(len(x),bool)
        for a,b in product([0,1],repeat=2):
            z=power((x&np.uint64(((1<<n)-1)^((1<<(n-2))|4)))|np.uint64((a<<(n-2))|(b<<2)),8)
            for i in range(32):
                for _ in range(2):
                    for q,v in [(0,a),(1,b)]:
                        ok&=(power((z&np.uint64(2**64-2))|q,3)&1)==v
                    if _==0:start=z
                    z=f(z)
                if (start==z).all():break
            unknown|=start!=z
        return ok&~unknown,int(unknown.sum())
    a,c=test(x);b,d=test(power(x,32))
    return dict(n=n,seeds=B,cold=int(a.sum()),warm=int(b.sum()),formed=int((~a&b).sum()),lost=int((a&~b).sum()),uncertified_cold=c,uncertified_warm=d)
if __name__=='__main__':
    write('sizes.csv',(count(n) for n in range(7,21)))
    write('larger.csv',(large(n) for n in (24,32,40,48,56,64)))
