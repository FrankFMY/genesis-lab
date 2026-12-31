"""Small checks of the memory and signal identities, separate from the discovery search."""
from model import *
import numpy as np
def laws():
    def aff(f):
        c=f&1;v=[(f>>j&1)^c for j in [1,2,4]]
        return all((f>>j&1)==(c^sum((j>>i&1)*v[i] for i in range(3))%2) for j in range(8))
    def mux(a,b,q):return b if q else a
    def parity(a,b,q):return a^b^q
    def tables(target):
        vals=set()
        for perm in itertools.permutations(range(3)):
            for mask in range(16):
                z=0
                for j in range(8):
                    a,b,q=((j^mask)>>i&1 for i in perm)
                    z|=(target(a,b,q)^(mask>>3))<<j
                vals.add(z)
        return sorted(vals)
    a=[f for f in range(256) if aff(f)]
    original=sum(mux(j>>2&1,j>>1&1,j&1)<<j for j in range(8))
    assert max(8-(original^f).bit_count() for f in a)==6
    m=tables(mux);p=tables(parity)
    assert not ({70,199}&set(m)) and 150 in p
    save('laws.json',dict(affine=a,mux=m,parity=p))
def extended(h,trials=256):
    rng=np.random.default_rng([3295791716,11,101,h])
    n=6*h
    def draw(n):return sum(int(w)<<(32*i) for i,w in enumerate(rng.integers(0,2**32,(n+31)//32,dtype=np.uint64)))&((1<<n)-1)
    m=(1<<h)-1
    def H(z):return rot(z,h,n)^z^rot(z,-h,n)
    def full(z,t):return evolve(z,t,150,n)
    errors=0;total=0
    z=H(H(draw(n)))
    for i in range(trials):
        a,b,sel=draw(h),draw(h),draw(h)
        if i==0:sel=m
        old=z
        x=(z&~sel)|(a&sel);w=H(x)
        assert i>=3 or w==full(x,h)
        predict=(w>>h)&m
        assert predict&sel==(z^(z>>h)^a)&sel
        expect=(z&~(sel|(sel<<h)))|(a&sel)|((b&sel)<<h)
        after=(w&~(sel<<(3*h)))|((b&sel)<<(3*h))
        z=H(H(after))
        assert i>=3 or z==full(after,2*h)
        assert z&((1<<(2*h))-1)==expect&((1<<(2*h))-1)
        assert rot(z,2*h,n)==z
        q=draw(h)
        assert (H((z&~m)|q)>>h)&m==((expect^(expect>>h)^q)&m)
        errors+=((predict^b)&sel).bit_count();total+=sel.bit_count()
    return dict(h=h,n=n,rounds=trials,exposed=total,change_or_initial=errors,after_wrong=0)
def clocks():
    data=[]
    for n in range(7,25):
        M=(1<<n)-1
        # Probe affine expressions at the zero vector and basis vectors. All remaining
        # inputs then follow by linearity. Warmup 32. Train at 0, after 2 at 6, read at 2.
        for gap in range(17):
            failures=0
            for i in range(n+4):
                z=evolve(1<<i if i<n else 0,32,150,n);a,b,q=[int(j==i) for j in range(n,n+3)]
                u=evolve(put(z,0,a,n),2,150,n);v=evolve(put(u,6,b,n),gap,150,n)
                y=evolve(put(v,0,q,n),2,150,n)>>2&1
                failures+=int(y!=a^b^q)
            data.append(dict(n=n,gap=gap,failed_basis=failures,percent=50 if failures else 100))
    write('timing.csv',data)
    print('timing',[(p['n'],p['gap']) for p in data if p['percent']==100])
def rhythm():
    # q,y presented at every tick as arbitrary external conditions, stored via raw updates.
    rng=np.random.default_rng([3295791716,11,44]);a=[]
    for k in (0,1,5,10,25,50,75,100):
        N=100001;Q=rng.integers(0,2,N);flip=rng.integers(0,100,N)<k
        theta=np.bitwise_xor.accumulate(flip.astype(np.int64));Y=Q^theta
        u,v=0,0;good=base=0
        for t in range(N):
            u,v=int(Q[t])^u^v,u^v^int(Y[t])
            if t:
                good+=int(u==Y[t]);base+=int(Q[t]==Y[t])
        assert good==N-1-int(flip[1:].sum())
        a.append(dict(percent=k,steps=N-1,correct=good,copy=base,changes=N-1-good))
    write('stream.csv',a)
if __name__=='__main__':
    laws();clocks();rhythm()
    write('scale.csv',(extended(1<<k) for k in range(11)))
