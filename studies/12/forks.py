"""Score all compatible dual basins on six sites. Selection is explicitly post hoc."""
from model import *
import numpy as np
n=6;M=63;H=4096
grid=np.arange(H,dtype=np.int32)
def keys(x,y):
    return [8*(x>>((j-1)%6)&1)+4*(x>>j&1)+2*(x>>((j+1)%6)&1)+(y>>j&1) for j in range(6)]
U=keys(grid&M,grid>>6);V=keys(grid>>6,grid&M)
@lru_cache(1024)
def col(f,b):
    return sum(((f>>k)&1)<<i for i,k in enumerate(V if b else U))
def make(f,g):return col(f,0)|(col(g,1)<<6)
def first_time(x,t,lut):
    for i in range(9):
        if x==t:return i
        x=int(lut[x])
    return -1
def forms(s):
    return {rot(v,j,6)^b for v in [s,int(bits(s,6),2)] for j in range(6) for b in (0,63)}
def cases():
    rs=read('exact6.csv');last=None;outs=[]
    for r in sorted(rs,key=lambda r:(r['f'],r['g'])):
        f,g=r['f'],r['g']
        if last!=(f,g):
            lut=make(f,g);end=lut
            for _ in range(12):end=end[end]
            last=(f,g)
        sa,za,sb,zb=[r[k] for k in ('sa','za','sb','zb')]
        a=sa+64*za;b=sb+64*zb
        assert lut[a]==a and lut[b]==b and (sa^sb).bit_count()==2 and za!=zb
        tt=[first_time(x^(1<<j),x,lut) for x in [a,b] for j in range(6)]
        assert min(tt)>0 and max(tt)<=8
        common=[sa^1<<j for j in range(6) if (sa^sb)>>j&1]
        never=0;static_rest=0;gaps=[]
        for s in common:
            for x in [a,b]:
                z=x&~63;v=s
                for j in range(1,65):
                    v=int(lut[v+z])&63
                    if v==(x&63):break
                assert v!=(x&63) or j>8
                never+=v!=(x&63)
                u=s+z
                traj=history(u,lambda t:int(lut[t]),8)
                gaps.append(sum(((y>>6)^(z>>6)).bit_count() for y in traj))
        wa=np.flatnonzero(end==a);wb=np.flatnonzero(end==b)
        weakA=np.flatnonzero((end==a)&((grid&63)!=sa)&((grid&63)!=sb)&((grid>>6)!=za)&((grid>>6)!=zb))
        weakB=np.flatnonzero((end==b)&((grid&63)!=sa)&((grid&63)!=sb)&((grid>>6)!=za)&((grid>>6)!=zb))
        overlap=np.intersect1d(weakA>>6,weakB>>6)
        pair_any=set()
        for x,y in [(a,b),(b,a)]:
            k=min(((int(z)>>6)^(x>>6)).bit_count() for z in np.flatnonzero((end==y)&((grid&63)==(x&63)))) if np.any((end==y)&((grid&63)==(x&63))) else 7
            pair_any.add(k)
        active=sum(int(end[x^(1<<j)]==x) for x in [a,b] for j in range(6,12))
        outs.append(dict(**r,never=never,distinct=int(sb not in forms(sa)),noncopy=int(za not in [sa,sa^63] and zb not in [sb,sb^63]),basinA=len(wa),basinB=len(wb),openA=len(weakA),openB=len(weakB),sameZ=len(overlap),z0=int(0 in overlap),maxT=max(tt),hidden_robust=active,flip=max(pair_any),signal_effort=sum(gaps)))
    write('forks.csv',outs)
    for k in ['never','distinct','noncopy','z0','maxT','hidden_robust','flip']:print(k,Counter(r[k] for r in outs))
    print('sameZ',sum(r['sameZ']>0 for r in outs))
    print('distinct',sorted((r for r in outs if r['distinct']),key=lambda r:(-r['never'],-r['z0'],-min(r['basinA'],r['basinB'])))[:2])
    print('switch',sorted(outs,key=lambda r:(-r['never'],r['flip'],-r['z0'],-min(r['basinA'],r['basinB'])))[:1])
if __name__=='__main__':cases()
