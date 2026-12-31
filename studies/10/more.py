from descent import traces,classify
import numpy as np
from world import *
def representations():
    B=16;m=1<<B
    ind=np.arange(m,dtype='uint32')
    rotarr=[((ind<<k)|(ind>>(16-k)))&65535 for k in range(B)]
    rev=np.array([int(format(int(x),'016b')[::-1],2) for x in ind],dtype=np.uint32)
    tables={**{'shift'+str(k):a for k,a in enumerate(rotarr)},
            **{'reverse'+str(k):a[rev] for k,a in enumerate(rotarr)},
            'min':np.minimum.reduce(rotarr),'max':np.maximum.reduce(rotarr)}
    results={k:Counter() for k in tables}
    for j in range(48):
        h,seen=traces(B,j);ok=seen==255
        for name,tab in tables.items():
            f=tab[h]
            for k,amount in fast(f,ok).items():results[name][k]+=amount
    rows=[dict(encoding=k,**v) for k,v in results.items()]
    write('conventions.csv',rows)
    return rows
def fast(f,ok):
    dest=np.r_[np.where(ok,f,65536),65536].astype('int32')
    fixed=int(np.sum(f[ok]==np.flatnonzero(ok)))
    g2=int(np.sum(ok[f[ok]]))
    for k in range(16):
        dest=dest[dest]
        if k==3 and int(dest.min())==65536:break
    alive=dest[dest!=65536]
    return dict(g2=g2,infinite=len(alive),cyclic=len(np.unique(alive)),fixed=fixed)
def waves(P=26156):
    # All sites affected by the initial packet lie in a window of width w+2t.
    w=16;N=32;b=w*N+1;n=2*b+w
    x=P<<b
    rows=[]
    for k in range(N+1):
        mask=0;count=0
        for j in range(-k,k+1,2):
            z=(x>>(b+j*w))&65535
            if z:
                assert z==P
                mask|=z<<(b+j*w);count+=1
        assert mask==x and count==(1<<k.bit_count())
        rows.append(dict(round=k,t=k*w,physical=count,isolated=1<<k))
        x=evolve90(x,w,n)
    write('waves.csv',rows)
    # Construct and exhaustively split both packets each generation in a quotient
    # by identical states. No spatial collisions between isolated worlds.
    z=P<<(2*w)
    for k in range(N):
        a=evolve90(z,w,5*w)
        assert a==((P<<w)|(P<<(3*w)))
    return rows[-1]
def diary(p,j,rule=90):
    n=48;z=(p<<16)^(p<<32)
    events=[];mem={};seq=0
    for t in range(16):
        a=local(z,n)[j];nxt=step(z,rule,n);v=(nxt>>j)&1;seq|=((z>>j)&1)<<t
        mem[a]=v
        events.append(dict(t=t,state=bitstring(z,48),triple=format(a,'03b'),observed=v,known=len(mem)))
        z=nxt
    learnt=sum(v<<k for k,v in mem.items()) if len(mem)==8 else None
    return events,learnt,seq
def demonstrate():
    P=26156;j=0
    events,law,child=diary(P,j)
    write('diary.csv',events)
    assert (child,law)==(P,90)
    # Start with only one word on a blank ring and a local memory with no observations.
    x=P;mem={};z=(P<<16)^(P<<32)
    for t in range(16):
        a=local(x,48)[j];x=step90(x,48);mem[a]=(x>>j)&1
    assert x==z
    start=len(mem)
    for t in range(16):
        a=local(x,48)[j];x=step90(x,48);mem[a]=(x>>j)&1
    assert x==z and len(mem)==8
    for _ in range(32):
        obs,law,child=diary(child,j,law)
        assert law==90 and child==P
    # intervening in the learnt law; recalibration with an 8-cell universal probe.
    probe=next(x for x in range(256) if len(set(local(x,8)))==8)
    mutations=[]
    for f in range(256):
        y=step(probe,f,8)
        m=fit(probe,y)
        learnt=sum(v<<k for k,v in m.items())
        assert learnt==f
        clipped=(90^f).bit_count()
        mutations.append(dict(target=f,unchanged=(8-clipped)/8,after_calibration=int(learnt==f)))
    write('calibration.csv',mutations)
    # All origin pairs for an observed snapshot, by number of available archived layers.
    return dict(p=P,j=j,word=bitstring(P,16),learned=law,warmup_keys=start,cycle_visited=len(mem),
                probe=bitstring(probe,8),first_complete=next(r['t']+1 for r in events if r['known']==8))
if __name__=='__main__':
    print(demonstrate(),waves());print(representations()[:1])
