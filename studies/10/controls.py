from descent import traces, classify
from world import *
import numpy as np
def closure_audit(h,ok,j,mode,good):
    m=len(h);x=np.arange(m,dtype='uint32')
    delta=h^x
    counts=np.bincount(delta[ok],minlength=m)
    s=np.flatnonzero(ok&(delta==0))
    single=counts[1<<np.arange(16)]
    survival=0;returns=0;active=0;flips=0
    for p in s:
        for i in range(16):
            q=int(p)^(1<<i)
            active+=int(ok[q])
            survival+=int(good[q])
            if good[q]:
                visited=set()
                while q not in visited:
                    visited.add(q);q=int(h[q])
                returns+=int(p in visited)
        # Flip a response of the law, keep the same initial ring; check divergence in the next 16 layers.
        for b in range(8):
            x0=(int(p)<<16)^(int(p)<<32);y=x0
            for t in range(16):
                x0=step90(x0,48);y=step(y,90^(1<<b),48)
                if x0!=y:
                    flips+=1;break
    return dict(mode=mode,j=j,fixed=len(s),one_word_total=16*len(s),active=active,survive=survival,
                regain=returns,table_changes=flips,allowed_shifts=int((counts>0).sum()),
                unique_shifts=int((counts==1).sum()),single_none=int((single==0).sum()),
                single_one=int((single==1).sum()),single_many=int((single>1).sum()),
                single_list=' '.join(map(str,single)))
def stats(vals):
    return {'mean':float(np.mean(vals)),'min':int(np.min(vals)),'max':int(np.max(vals)),
            'low':int(np.sort(vals)[6]),'high':int(np.sort(vals)[249]),'median':float(np.median(vals))}
def controls(N=256):
    canon=np.array([min(rot(i,j,16) for j in range(16)) for i in range(1<<16)],dtype='uint32')
    edits=[];runs=[];summary={}
    datasets=[traces(16,j) for j in range(48)]
    for mode,seed in [('fixed',1791091376),('canonical',4249721266)]:
        rng=np.random.Generator(np.random.PCG64(seed))
        sums=np.zeros((N,3),dtype='int64')
        expected=0
        for j,(raw,mask) in enumerate(datasets):
            h=raw if mode=='fixed' else canon[raw]
            ok=mask==255;indices=np.flatnonzero(ok)
            _,_,good=classify(h,ok)
            edits.append(closure_audit(h,ok,j,mode,good))
            # Each eligible node becomes 0..M-1. Sentinel M is a failed launch.
            M=indices.size
            lut=np.full(65536,M,dtype='int32');lut[indices]=np.arange(M)
            links=lut[h[indices]]
            expected+=np.sum(links!=M)/M
            selfidx=np.arange(M,dtype='int32')
            for s in range(N):
                perm=rng.permutation(links)
                sums[s,2]+=np.sum(perm==selfidx)
                # Iterated jumps until all failed, or all survivors have entered cycles.
                dest=np.r_[perm,np.int32(M)]
                for k in range(16):
                    dest=dest[dest]
                    if k==3 and int(dest.min())==M:break
                else:
                    alive=dest[dest!=M]
                    sums[s,0]+=len(alive)
                    sums[s,1]+=len(np.unique(alive))
        for r,(a,b,c) in enumerate(sums):
            runs.append(dict(mode=mode,trial=r,infinite=int(a),cyclic=int(b),fixed=int(c)))
        localrows=[r for r in edits if r['mode']==mode]
        summary[mode]=dict(surrogate={k:stats(sums[:,i]) for i,k in enumerate(['infinite','cyclic','fixed'])},
                           analytic_expected_fixed=expected,
                           interventions={k:sum(r[k] for r in localrows) for k in list(localrows[0])[2:-1]},
                           at_fixed={k:sum(r[k] for r in localrows if r['fixed']) for k in ['single_none','single_one','single_many']})
    write('shuffle.csv',runs);write('perturb.csv',edits)
    return summary
if __name__=='__main__':print(controls())
