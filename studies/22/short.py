"""Post hoc minimal rehearsal, using the old votes alone to produce the four symbols."""
from itertools import permutations,product
from collections import Counter
from common import save
from functools import lru_cache

probes=[tuple(map(int,s))for s in ('000111','011002','102020','220200')]
objects=list(product(range(4),repeat=6))
lesson=[(x,y,z,(x+y)%4,(y+z)%4,(x+z)%4)for x,y,z in product(range(4),repeat=3)]
reserved=sorted(set(objects)-set(lesson)-set(probes))
def infer(values):
    # The repeated pair determines the feature. Three distinct observed
    # symbols determine the three used entries of the relabelling.
    if len(set(values))!=3:return None
    i,j=next((i,j)for i in range(4)for j in range(i)if values[i]==values[j])
    col,= [c for c in range(6)if probes[i][c]==probes[j][c]]
    f={x[col]:v for x,v in zip(probes,values,strict=True)}
    f[3],=set(range(4))-set(values)
    return col,tuple(f[i] for i in range(4))

def table():
    for k,f in product(range(6),permutations(range(4))):
        freq=Counter((i,v,f[x[k]]) for x in lesson for i,v in enumerate(x))
        def recall(x):
            return max(range(4),key=lambda l:sum(freq[i,v,l]for i,v in enumerate(x)))
        answers=tuple(map(recall,probes))
        col,g=infer(answers)
        hits=sum(g[x[col]]==f[x[k]]for x in reserved)
        wrong=detected=0
        for i in range(4):
            for d in (1,2,3):
                y=list(answers);y[i]=(y[i]+d)%4
                result=infer(y)
                if result is None:detected+=1
                else:
                    assert result!=(k,f)
                    wrong+=1
        yield dict(axis=k,code=''.join(map(str,f)),answers=''.join(map(str,answers)),
                   n=len(reserved),hits=hits,detected=detected,silent=wrong)

@lru_cache(None)
def partitions(m,q):
    if not m:return int(q==0)
    if q<=0 or q>m:return 0
    return q*partitions(m-1,q)+partitions(m-1,q-1)
def capacity(m,q):return partitions(m,q-1)+partitions(m,q)

def check():
    assert not set(probes)&set(lesson) and len(reserved)==4028
    assert [capacity(m,4)for m in range(3,6)]==[1,7,35]
    rs=list(table())
    assert len({r['answers']for r in rs})==len(rs)==144
    assert all(r['hits']==4028 and r['detected']+r['silent']==12 for r in rs)
    print('Four-probe holdout',sum(r['hits'] for r in rs),
          'silent corruptions',sum(r['silent']for r in rs),'of',144*12)
    return rs
if __name__=='__main__':save('short',check())
