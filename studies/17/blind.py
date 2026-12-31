"""A position-symmetric extension, with exact finite-time and long-run checks."""
from collections import defaultdict
from itertools import product
from common import F, M, T, ratio, save
from stationary import solve


def kernel(mass, retention=F(1,2)):
    return sum((1-retention)**i for i in mass)/len(mass)


def wiring(self_target,source=False,ghost=0):
    # For arithmetic only, call the register reached by U first. Permuting
    # coordinates leaves all Hamming distances within that tag unchanged.
    return [(u,u,x,u if self_target else x)+((x,)if source else ())+ghost*(u if not self_target else x,)
             for u,x in product(range(2),repeat=2)]


def distances(words):
    return [sum(x!=y for x,y in zip(words[0],w))for w in words]


def trajectory(m=M):
    # Within-tag codes are (U, U, X, V) where V was actually emitted.
    # Advancing the other tag has no effect on a bank.
    live,external=[tuple(sum(v<<i for i,v in enumerate(w))for w in wiring(b))for b in (True,False)]
    histories={():0}
    queues=[()]
    mass=[]
    succ={}
    def add(sequence):
        if sequence and sequence[0]>=8:
            sequence=tuple(v^15 for v in sequence)
        if sequence not in histories:
            histories[sequence]=len(queues)
            queues.append(sequence)
        return histories[sequence]
    for i,seq in enumerate(queues):
        mass.append(sum(16>>((v^w).bit_count()) for v in seq for w in seq))
        for law in (live,external):
            succ[i,law]=tuple(add((seq+(x,))[-m:]) for x in law)
    pop={(0,0):1}
    den=1
    scale=8*m*m*16
    result=[]
    for t in range(2*T+1):
        a,b=(live,external) if t<T else (external,live)
        nextA=[succ[i,a] for i in range(len(queues))]
        nextB=[succ[i,b] for i in range(len(queues))]
        out=defaultdict(int)
        total_a=0
        assert sum(pop.values())==den
        for (u,v),freq in pop.items():
            w=scale//2+mass[u]-mass[v]
            wa,wb=freq*w,freq*(scale-w)
            total_a+=wa
            if t==2*T:continue
            for i in nextA[u]:out[i,v]+=wa
            for j in nextB[v]:out[u,j]+=wb
        p=F(total_a,den*scale)
        y=p if t<T else 1-p
        result.append(dict(trial=t+1,states=len(pop),match=ratio(y.numerator,y.denominator),exact=y))
        pop=out
        den*=scale*4
    return result


def two():
    # m=2. On any update the new within-bank distance is independent
    # of the preceding symbol. Keep the four possible source differences.
    a,b=[distances(wiring(i))for i in [True,False]]
    ss=list(product(range(4),repeat=2))
    t=[[0]*len(ss) for _ in ss]
    p=[]
    for i,(l,r) in enumerate(ss):
        num=128+(16>>a[l])-(16>>b[r])
        p.append(F(num,256))
        for k in range(4):
            t[ss.index((k,r))][i]+=num
            t[ss.index((l,k))][i]+=256-num
        t[i][i]-=1024
    v=solve([x+[0] for x in t[:-1]]+[[1]*17])
    assert min(v)>0 and sum(v)==1
    assert all(sum(x*y for x,y in zip(row,v))==0 for row in t)
    return sum(x*y for x,y in zip(v,p))


def bound(m):
    # Delta is the difference of the mean masked collision kernels.
    # M denotes the per-bank value for two different visits.
    c=F(m-1,8*m)
    delta=F(1,32)
    va,vb=F(571,4096),F(531,4096)
    lo=F(1,2)-c
    factor=F(1,2)*c*c/(lo*lo)
    lower=F(1,2)+c*(delta-2*c*va/(lo*m*(m-1)))/(1+factor)
    upper=F(1,2)+c*(delta+2*c*vb/(lo*m*(m-1)))/(1-factor)
    return lower,upper


def main():
    variants=[('blind',False,0),('source_seen',True,0),('one_other_copy',False,1),
              ('two_other_copies',False,2)]
    out=[]
    for name,src,ghost in variants:
        a,b=[distances(wiring(s,src,ghost)) for s in [True,False]]
        for k in range(17):
            h=F(k,16)
            x,y=kernel(a,h),kernel(b,h)
            if name=='blind':assert x-y==(1-h)*h*h/4
            if name in ('source_seen','one_other_copy'):assert x==y
            out.append(dict(model=name,retain=h,K_self=x,K_other=y,
                            p_self=F(1,2)+F(M-1,8*M)*(x-y)))
    save('blind',out)
    limits=[]
    for m in (2,3,4,8,16,32,64,256,1024):
        lo,hi=bound(m)
        assert lo>F(1,2)
        r=two() if m==2 else ''
        if r:assert lo<=r<=hi
        limits.append(dict(m=m,lower=lo,upper=hi,exact=r))
    save('blind_bounds',limits)
    t=trajectory()
    save('blind_free',t)
    print('Blind exact 32, 33 and 65',*(t[i-1]['match'] for i in (32,33,65)))


if __name__=='__main__':main()
