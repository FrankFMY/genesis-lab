import numpy as np
from world import OUT,write,Counter,step90,bitstring
def traces(B,j):
    n=B*3
    P=np.arange(1<<B,dtype=np.uint64)
    x=(P<<B)^(P<<(2*B));h=np.zeros(len(P),dtype=np.uint32)
    seen=np.zeros(len(P),dtype=np.uint16)
    for t in range(B):
        a=((x>>((j-1)%n))&1).astype('uint16')
        b=((x>>j)&1).astype('uint16')
        c=((x>>((j+1)%n))&1).astype('uint16')
        h|=b.astype('uint32')<<t
        seen|=1<<(4*a+2*b+c)
        x=((x<<1)|(x>>(n-1)))^((x>>1)|((x&1)<<(n-1)))
        x&=(1<<n)-1
    assert np.all(x==((P<<B)^(P<<(2*B))))
    return h,seen
def classify(h,ok):
    # Partial deterministic map. -1 as absorbing failure via the extra array slot.
    m=len(h)
    jump=np.r_[np.where(ok,h,m),m].astype(np.int32)
    counts={}
    for k in range(17):
        counts[1<<k]=int((jump[:m]!=m).sum())
        if k<16:jump=jump[jump]
    good=jump[:m]!=m
    cyc=np.unique(jump[:m][good])
    assert ok[cyc].all()
    # enumerate closed components once
    cycles=[];done=set()
    for start in cyc.tolist():
        if start in done:continue
        x=start; path=[]
        while x not in done:
            path.append(x);done.add(x)
            x=int(h[x])
        assert x==start
        cycles.append(path)
    return counts,cycles,good
def allmaps():
    B=16;m=1<<B
    ind=np.arange(m,dtype='uint32')
    canon=np.minimum.reduce([((ind<<k)|(ind>>(16-k)))&65535 for k in range(B)])
    pop=np.array([v.bit_count() for v in range(256)])
    rows=[];cycles=[];hist=Counter()
    for j in range(48):
        h,seen=traces(B,j)
        hits=np.bincount(pop[seen],minlength=9)
        for k,r in enumerate(hits):hist[k]+=int(r)
        ok=seen==255
        for mode,d in [('fixed',h),('canonical',canon[h])]:
            counts,c,good=classify(d,ok)
            count_cycles=Counter(map(len,c))
            rows.append(dict(mode=mode,j=j,**{'g'+str(k):v for k,v in counts.items()},infinite=int(good.sum()),cyclic=sum(map(len,c)),loops=len(c),longest=max(map(len,c),default=0),fixed=count_cycles[1]))
            for path in c:
                cycles.append(dict(mode=mode,j=j,length=len(path),packets=' '.join(map(str,path))))
    write('maps.csv',rows)
    if cycles:write('orbits.csv',cycles)
    return dict(coverage=hist,total=m*48,summary={mode:{k:sum(r[k] for r in rows if r['mode']==mode) for k in ('g1','g2','g4','g8','g16','g32','infinite','cyclic','loops','fixed')} for mode in ('fixed','canonical')},
                spectrum={mode:Counter(int(r['length']) for r in cycles if r['mode']==mode) for mode in ('fixed','canonical')})
if __name__=='__main__':print(allmaps())
