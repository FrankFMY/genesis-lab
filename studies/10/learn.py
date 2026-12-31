"""Counting apparent time directions via bitwise parallel evaluation."""
import numpy as np
from world import local,write,Counter
def orientation(n,radii):
    # each input word has n-bit masks grouping positions with identical contexts
    m=1<<n
    x=np.arange(m,dtype='uint32')
    ctx=np.array([local(i,n) for i in range(m)],dtype='uint8')
    unique=np.array([len(set(c)) for c in ctx],dtype='int16')
    bit=np.array([1<<j for j in range(n)],dtype='uint32')
    # For reverse candidate, compare all pairs of positions at distances 1..n/2.
    # bad iff reverse input neighbourhoods agree but output bits differ.
    def rot(y,s):return ((y<<s)|(y>>(n-s)))&(m-1)
    near=np.zeros((len(radii),n//2,m),dtype='uint32')
    for j in range(1,n//2+1):
        diff=rot(x,j)^x
        for ri,r in enumerate(radii):
            change=diff.copy()
            for a in range(1,r+1):change|=rot(diff,a)|rot(diff,n-a)
            near[ri,j-1]=~change&(m-1)
    diff=np.array([rot(x,j)^x for j in range(1,n//2+1)])
    rows=[];full=unique==8
    for f in range(256):
        y=(((f>>ctx.astype('uint16'))&1)*bit).sum(1).astype('int32')
        for ri,r in enumerate(radii):
            certain=np.bitwise_or.reduce(near[ri][:,y]&diff,0)!=0
            rows.append(dict(width=n,rule=f,reverse_radius=r,transitions=m,oriented=int(certain.sum()),
                             full_table=int(full.sum()),both=int((certain&full).sum())))
    write(f'orientation{n}.csv',rows)
    out={}
    for r in radii:
        select=[s for s in rows if s['reverse_radius']==r]
        d={k:sum(s[k] for s in select) for k in ['transitions','oriented','full_table','both']}
        out[r]=dict(total=d,medium=select[90])
    return out
if __name__=='__main__':print(orientation(8,[1,2,3]),orientation(12,[1,2,3,4,5]))
