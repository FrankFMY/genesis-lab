"""Standalone scalar reproduction of three examples. Python 3.10+ standard library only."""
import itertools as it
from collections import Counter, defaultdict
worlds=[
('G', 8088708, 22,-1,
[78,39,9,183,102,183,107,22,73,161,52,15,204,17,248,82,120,18,158,176,22,190,215,148],
(128,72,71,76,80,78,86),(100,8,160,166)),
('H0',15712579,9,1,
[157,66,145,1,146,183,179,164,240,150,198,158,20,99,210,60,188,81,87,78,169,5,230,24],
(96,60,57,63,72,63,75),(34,4,138,150)),
('H1',16489675,10,1,
[43,15,74,8,3,254,34,170,84,150,191,214,22,131,215,37,142,133,99,202,37,247,17,109],
(78,46,45,47,46,45,49),(40,46,98,98))]
def evolve(seed,site,d,F):
    # Every state is a pair of immutable tuples. Detect the first repeat of the full world.
    N=len(F);X=tuple(seed>>j&1 for j in range(N));F=tuple(F)
    assert all(F[j] not in (105,150) or F[(j+k)%N]!=150 for j in range(N) for k in (-1,1))
    seen={};path=[]
    while (X,F) not in seen:
        seen[X,F]=len(seen)
        path.append([X[(site+d*k)%N] for k in [-1,0,1,2]])
        def around(V,j):return (V[j-1],V[j],V[(j+1)%N])
        def vote(v):return sum(1<<i for i in range(8) if sum((f>>i)&1 for f in v)>=2)
        def advance(j):
            a,b,c=around(X,j)
            return F[j]>>(4*a+2*b+c)&1
        X,F=tuple(map(advance,range(N))),tuple(vote(around(F,j)) for j in range(N))
    assert F[site]==F[(site+d)%N]==150
    return path[seen[X,F]:]
def solve(C):
    n=len(C);records=[]
    for i,(q,u,v,y) in enumerate(C):
        a,b=C[i-1][0],C[i-1][3]
        output=C[(i+1)%n][1]
        assert output==q^a^b
        records.append((q,a,b,C[i-2][3],y,C[(i+1)%n][3],C[(i+2)%n][3],output))
    assert len({r[:3] for r in records})==8
    def best(target,columns):
        hist=defaultdict(Counter)
        for t in records:hist[tuple(t[k] for k in columns)][t[target]]+=1
        return sum(max(cc.values()) for cc in hist.values())
    results=[n]
    for target in [4,6]:
        results.append(sum(r[target]==r[7] for r in records))
        for size in (2,3):
            results.append(max(best(target,keys) for keys in it.combinations(range(target),size)))
    return tuple(results)
def machine(C,f,g,m):
    # Run until a memory value repeats at the same cycle boundary.
    seen={};a=b=rounds=0;n=len(C)
    while m not in seen:
        seen[m]=(a,b,rounds)
        for i,(q,u,v,y) in enumerate(C):
            o=(f>>(2*m+q))&1
            a+=o==y;b+=o==C[(i+2)%n][3]
            m=(g>>(4*m+2*q+y))&1
        rounds+=1
    x,y,r=seen[m]
    return (2*(a-x)//(rounds-r),2*(b-y)//(rounds-r))
if __name__=='__main__':
    assert __debug__
    for name,seed,p,d,tables,expected,ref in worlds:
        c=evolve(seed,p,d,tables);v=solve(c)
        assert v==expected
        s=[machine(c,*k) for k in it.product(range(16),range(256),range(2))]
        a,b=zip(*s);values=(sum(x>2*v[1] for x in a),sum(x>2*v[4] for x in b),max(a),max(b))
        assert values==ref
        print(name,'period, now, best2, best3, future, best2, best3 =',v)
        print(name,'better one-bit machines for now & future, best scores over two cycles =',values)
