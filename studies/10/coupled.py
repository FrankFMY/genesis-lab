from descent import traces
from world import *
import numpy as np
def coupled():
    # Build paired dynamics in single-clock steps, no records, resets, or readout tables.
    # After step 16 the tail is periodic with a period dividing 32.
    def f(x):return (((x<<1)|(x>>47))&((1<<48)-1)) ^ ((x>>1)|((x&1)<<47))
    # Parent states at t=0 are (0,P,P).
    positions=[];allcounts=Counter()
    for j in range(48):
        p=np.arange(65536,dtype='uint64')
        x=(p<<16)^(p<<32);y=0*x
        for t in range(16):
            y=f(y)^((x>>j)&1)
            x=f(x)
        origin=x.copy();first=y.copy()
        q=np.zeros(p.shape,dtype='uint8')
        for k in range(1,33):
            y=f(y)^((x>>j)&1)
            x=f(x)
            if k in (1,2,4,8,16,32):
                q[(q==0)&(x==origin)&(y==first)]=k
        assert np.all(q!=0) and np.all(y==first)
        nonzero=int(np.count_nonzero(first))
        # w is nonzero exactly when a nonzero history was emitted.
        assert np.count_nonzero(q==32)==nonzero
        hist=np.bincount(q,minlength=33)
        counts={str(k):int(hist[k]) for k in (1,2,4,8,16,32)}
        allcounts.update(counts)
        positions.append(dict(j=j,**counts))
    write('coupled.csv',positions)
    seq=[]
    p=26156
    for how,x_init in [('single',p),('cycle',(p<<16)^(p<<32))]:
        for link in ['off','one','three']:
            mask={'off':0,'one':1,'three':1+(1<<16)+(1<<32)}[link]
            x=x_init;y=0;observed={}
            for t in range(113):
                if (x,y) in observed:
                    first=observed[x,y];period=t-first;break
                observed[x,y]=t
                seq.append(dict(start=how,link=link,t=t,x=bitstring(x,48),y=bitstring(y,48)))
                x,y=step90(x,48),step90(y,48)^((x&1)*mask)
            else:raise AssertionError
            assert period==(32 if link=='one' else 16)
    write('pair_trace.csv',seq)
    return dict(periods=dict(allcounts),sample=[dict(start=s,link=l,unique=sum(z['link']==l and z['start']==s for z in seq)) for s in ('single','cycle') for l in ('off','one','three')])
if __name__=='__main__':
    a=coupled()
    print(a)
    (OUT/'coupled.json').write_text(json.dumps(a,indent=2)+'\n')
