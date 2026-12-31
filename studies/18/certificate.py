"""Short standalone checks. Uses only Python's standard library and no archives."""
from fractions import Fraction as Q
from itertools import product, permutations
from collections import Counter
from math import factorial

def encoders():
    # Test the raw gates via their four sets of possible first-visit observations.
    gate_count=0
    for g in product((0,1),repeat=4):
        for w in product((0,1),repeat=8):
            cells={}
            for x,u,y in product((0,1),repeat=3):
                cells.setdefault((x^u,x^y),set()).add((g[x+2*u],w[x+2*u+4*y]))
            gate_count+=len({next(iter(v)) for v in cells.values() if len(v)==1})==4
    assert gate_count==8
    for faithful in [False,True]:
        # One mark or none per cell, encoded as -1 for blank.
        possible=[(0,0),(0,1),(1,0)]+([]if faithful else [(1,1)])
        allowed={}
        for i,j in product((-1,0,1),repeat=2):
            worlds=[(h,b)for h,b in possible if i in (-1,b)and j in(-1,b^h)]
            if not worlds:
                allowed[i,j]=6
            elif len({h for h,b in worlds})==1:
                allowed[i,j]=1
            else:
                allowed[i,j]=4 if i==j==-1 else 2
        n=1
        for v in allowed.values():n*=v
        assert n==(96 if faithful else 64)
        print('Passing tables with raw encoder',gate_count*n,'of',4096*6**9)
        assert Q(gate_count*n,4096*6**9)==1/Q(53747712 if faithful else 80621568)
    assert Q(2**6,6**9)==Q(1,157464)

def costs():
    # Three requirements from the cue histories. Two actions yield exact H.
    # After one, enumerate each of the four possible rules to stop or continue.
    for i in range(49):
        a=Q(i,96)
        worlds={(0,0):Q(1,4),(0,1):Q(1,4),(1,0):(1-a)/2,(1,1):a/2}
        for d in (0,1):
            buckets=[Counter(),Counter()]
            for (h,b),p in worlds.items():
                r=b^(h*d)
                buckets[int(r!=d)][h]+=p
                assert r^(b^(h*(1-d)))==h
            values=[]
            for take in product((0,1),repeat=2):
                cost=1+sum(sum(v.values())*t for t,v in zip(take,buckets))
                best=sum(sum(v.values()) if t else max(v.values())for t,v in zip(take,buckets))
                values.append(best-Q(1,2)-cost/4)
                if take==(1,0):assert best==1-a/2 and cost==(7-2*a)/4
            assert max(values)==max(Q(0),(1-6*a)/16)
    print('49 leakage levels, both motor choices, all continuation choices verified.')

def lower():
    # Compare every unresolved status word with every other one.
    def status(w,c,d,r):
        if not w[c]:return 2
        u,y=divmod(w[c]-1,2)
        return (y^r) if u!=d else (2 if r==y else -1)
    for n in range(1,4):
        reps=[]
        for w in product(range(5),repeat=n):
            row=[status(w,c,d,r)for c,d,r in product(range(n),range(2),range(2))]
            for p in reps:assert any(x>=0 and y>=0 and x!=y for x,y in zip(row,p))
            reps.append(row)
        assert len(reps)+2==5**n+2
    assert Q(2*factorial(6),3**5*6**2*7**16)==Q(40,8075602128413043)
    print('One-record separating continuations through three colours verified.')

def exposure():
    # Free faithful play for either first direction. Per direction one continuing
    # instruction, three required parks and three fixed route values.
    p=Q(2,3)*Q(1,3)*Q(1,6)**3
    assert p==Q(1,972)
    assert Q(2,3)*Q(1,3)**2*Q(1,6)**5==Q(1,104976)
    # A finite witness of positive probability for consolidation in the natural process.
    # The first command switches between 0 and 1 while the two tested orders consolidate.
    patterns=[(0,2),(1,2),(0,2),(1,2),(0,0),(1,1),(0,0),(1,1),
              (0,1),(1,0),(0,1),(1,0),(0,2),(0,2)]
    target=[0,2,4,4,4,None,0,5,4]
    last={}; locked={}
    for d,w in patterns:
        q=0
        for tick in range(3):
            a=(2*d if q==0 else target[q])
            if q in locked:assert a==locked[q]
            if last.get(q)==a:locked[q]=a
            last[q]=a
            if a>=4:break
            r=(a//2) if w==2 else w
            q+=(1+r)*3**(a//2)
    assert len(locked)==8 and all(locked.get(k)==v for k,v in enumerate(target))
    print('14-episode positive-probability witness, free and latent history fractions verified.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    encoders();costs();lower();exposure()
