from descent import traces
import numpy as np
from world import *
def connections():
    m=65536
    pairs=[traces(16,j) for j in range(48)]
    canon=np.array([min(rot(i,j,16) for j in range(16)) for i in range(m)],dtype='uint32')
    h=np.array([a for a,_ in pairs]);u=np.array([b for _,b in pairs])
    for r in [1,2,48]:
        ok=np.bitwise_or.reduce([np.roll(u,-j,axis=0) for j in range(r)])==255
        for mode,hh in [('fixed',h),('canonical',canon[h])]:
            yield mode,r,np.where(ok,hh,m)
def core(dest,k):
    live=np.r_[np.ones(65536,dtype='bool'),False]
    while True:
        count=live[dest].sum(0)
        new=(count>=k)
        if np.array_equal(new,live[:-1]):break
        assert np.all(new<=live[:-1])
        live[:-1]=new
    return live[:-1]
def branch():
    out=[];curves=[]
    for mode,r,dest in connections():
        lo,hi=0,49
        while hi-lo>1:
            k=(hi+lo)//2
            if core(dest,k).any():lo=k
            else:hi=k
        S=core(dest,lo);cnt=int(S.sum())
        p=lo/48
        bound=0 if lo<=24 else (2*p-1)/p**2*cnt/65536
        # lower bound for each family via a pointwise subsolution
        m=65536
        z=np.r_[np.ones(m),0.]
        for t in range(1,33):
            q=z[dest].mean(0)
            z[:m]=q*(2-q)
            curves.append(dict(mode=mode,sites=r,gen=t,mean=float(z[:m].mean())))
        out.append(dict(mode=mode,sites=r,threshold=lo,size=cnt,strict_lower=bound,g32=float(z[:m].mean())))
        print(out[-1],flush=True)
    write('branch_core.csv',out);write('branch_survival.csv',curves)
    return out
if __name__=='__main__':branch()
