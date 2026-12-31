"""Reaudit prior classical models. Pure Python. No fitting parameters."""
from genesis import save
from collections import Counter
from itertools import product
def compose():
    S=range(8)
    def sig(w):
        return {(x^y,w[x]^w[y]) for x in S for y in range(x+1)}
    def ok(a,b):
        # If two distinct candidate output vectors can agree with the same
        # local functions, uniqueness fails. Mean solution count is one.
        return all(not(u|v) or (u|v)&~(k|l) for u,k in a for v,l in b)
    counts=Counter()
    valid=[]
    for rule in range(4096):
        w=[sum(((rule>>(4*i+((x>>((i+1)%3))&1)+2*((x>>((i+2)%3))&1)))&1)<<i
               for i in range(3)) for x in S]
        h=sig(w)
        if ok(h,[(0,0)]):
            valid.append(h)
    assert len(valid)==744
    degree=[sum(ok(h,k) for k in valid) for h in valid]
    assert sum(degree)==96320
    counts.update(degree)
    save('composition',[['partners','count']]+sorted(counts.items()))
    print('degree',counts,flush=True)
    dist={d:c/744 for d,c in counts.items()}
    compat={}
    for i,h in enumerate(valid):
        row=Counter(degree[j] for j,k in enumerate(valid) if ok(h,k))
        assert compat.setdefault(degree[i],row)==row
    rows=[['replacement','t','cyclic','isolated']]
    for mutation in [0,.001,.1]:
        pop=dist.copy()
        for t in range(1001):
            if t in (0,1,5,10,50,100,1000):
                rows.append([mutation,t,pop[8]+pop[32],pop[744]])
            w={i:pop[i]*sum(pop[j]*k/counts[j] for j,k in row.items())
               for i,row in compat.items()}
            pop={d:(1-mutation)*v/sum(w.values())+mutation*dist[d] for d,v in w.items()}
    save('selection',rows)

def audit(n):
    N=1<<n
    triples=[[(x>>((i-1)%n)&1)+2*(x>>i&1)+4*(x>>((i+1)%n)&1) for i in range(n)] for x in range(N)]
    masks=[sum(1<<j for j in set(row)) for row in triples]
    count=longest=gap=0
    for rule in range(256):
        F=[sum(((rule>>j)&1)<<i for i,j in enumerate(row)) for row in triples]
        seen=bytearray(N*N)
        for z in range(N*N):
            if seen[z]:continue
            u=z
            t=cover=0
            first=[-1]*8
            last=[-1]*8
            while not seen[u]:
                seen[u]=1
                x,y=divmod(u,N)
                mask=masks[x]
                cover|=mask
                while mask:
                    j=mask.bit_length()-1
                    mask^=1<<j
                    if first[j]==-1:first[j]=t
                    elif t-last[j]>gap:gap=t-last[j]
                    last[j]=t
                u=y*N+(x^F[y])
                t+=1
            assert u==z
            if cover==255:count+=t
            longest=max(longest,t)
            for a,b in zip(first,last):
                if a>=0:gap=max(gap,t+a-b)
    return [n,256*N*N,count,longest,gap,gap+2]
if __name__=='__main__':
    compose()
    rows=[audit(n) for n in (6,8)]
    print(rows)
    assert rows==[[6,1048576,907032,384,21,23],[8,16777216,15826176,7320,32,34]]
    save('reversible',[['bits','cases','identified','longest','max_gap','snapshots']]+rows)
