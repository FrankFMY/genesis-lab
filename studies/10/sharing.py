from descent import traces
import numpy as np
from world import *
def sharing():
    m=65536
    pairs=[traces(16,j) for j in range(48)]
    canon=np.array([min(rot(i,j,16) for j in range(16)) for i in range(m)],dtype='uint32')
    h=np.array([a for a,_ in pairs]);u=np.array([b for _,b in pairs])
    table=np.zeros_like(u)
    out=[];bounds=[]
    v=np.arange(m,dtype='uint32')
    for _ in range(16):v=h[15,v]
    assert not v.any()
    for r in range(1,49):
        table|=np.roll(u,1-r,axis=0)
        if r not in [1,2,4,8,16,24,48]:continue
        ok=table==255
        for mode,hh in [('fixed',h),('canonical',canon[h])]:
            tr=np.where(ok,hh,m)
            alive=np.r_[np.ones(m,dtype='bool'),False]
            hist=[]
            while True:
                live=np.all(alive[tr],axis=0)
                lost=int(alive[:m].sum()-live.sum())
                if not lost:break
                hist.append(lost)
                alive[:m]=live
            counts=np.r_[np.ones(m,dtype='int64'),np.int64(0)]
            vals={}
            for t in range(1,33):
                if t<=6:
                    counts[:m]=np.sum(counts[tr],axis=0)
                    den=48**t
                    prob=counts/den
                    if t<=max(1,len(hist)):
                        bounds.append(dict(mode=mode,sites=r,gen=t,max_paths=int(counts.max()),all_paths=den))
                else:prob[:m]=prob[tr].mean(axis=0)
                if t in [1,2,4,8,16,32]:vals['g'+str(t)]=float(prob[:m].mean())
            assert int(ok.sum())==int(vals['g1']*m*48+.5)
            out.append(dict(mode=mode,sites=r,first=int(ok.sum()),immortal=int(alive.sum()),
                            failure_histogram=' '.join(map(str,hist)),**vals))
    write('sharing.csv',out);write('bounds.csv',bounds)
    return out
if __name__=='__main__':print(sharing()[-2:])
