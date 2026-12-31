"""Small independent checks. No CSV, compiler, random seed or package required."""
from fractions import Fraction as F
from collections import Counter
from itertools import product,combinations,permutations

def delayed():
    timely,late=Counter(),Counter()
    for x,z,d in product(range(2),repeat=3):
        timely[x,z,x^z]+=1
        late[x,d,x^z]+=1
    def marginal(t,indices):
        d=Counter()
        for row,n in t.items():d[tuple(row[j]for j in indices)]+=n
        return d
    for i in combinations(range(3),2):assert marginal(timely,i)==marginal(late,i)
    coll=lambda t:sum(F(n,sum(t.values()))**2 for n in t.values())
    a,b=coll(timely),coll(late)
    assert (a,b)==(F(1,4),F(1,8))
    assert (4*a+b)/(4*a+6*b)==F(9,14)
    # At depth 2 the five collisions in the two episodes all require X to match.
    def harmonic(k):
        inv=0
        for match in product((False,True),repeat=6):
            w=F(1,2)
            for i,event in enumerate(match[1:]):
                p=F(1,2 if i<k else 4)
                w*=p if event else 1-p
            inv+=w/F(5+match[0]*sum(match[1:]),10)
        return 1/inv
    a,b=harmonic(4),harmonic(0)
    print('Depth 2 by direct matching',float(a/(a+b)))
    return a/(a+b)

def chain():
    # One permutation path among 27. Crossing an unrelated channel forgets the symbol.
    weights=[]
    for a,b,c in product(range(3),repeat=3):
        weights.append((a,F(1)if a==b==c==0 else F(1,4)))
    hits=sum(w for a,w in weights if a==0)/sum(w for a,w in weights)
    assert hits==F(2,5)
    assert hits+(1-hits)/4==F(11,20)
    print('Balanced return walk',hits,'and forecast',F(11,20))

def spread():
    # Identity routes suffice after relabelling. Propagate actual integer
    # pair co-occurrences, without using the closed-form response formula.
    tuples=list(product(range(4),repeat=3))
    def cells(t):return [4*i+v for i,v in enumerate(t)]
    edges=Counter((i,j)for t in tuples for i in cells(t)for j in cells(t))
    win=loss=flat=0
    for demo in product(range(4),repeat=4):
        h=[demo.count(j)for j in range(4)]
        u=h+[0]*8
        for _ in range(3):u=[sum(edges[a,b]*u[b]for b in range(12))for a in range(12)]
        assert u==[4096*(8+x) for x in h]+[36864]*8
        def choose(f):
            v=f(u)
            return F(u[:4].count(v),u.count(v))
        assert choose(max)==choose(min)
        win+=choose(max);loss+=F(u[4:8].count(max(u)),u.count(max(u)))
        flat+=len(set(u))==1
    assert (flat,win/256,loss/256)==(24,F(15,16),F(1,32))
    assert win/256+(1-win/256)/4==F(61,64)
    print('All 256 cue strings, source',win/256,'unseen swap',loss/256,'forecast',F(61,64))

def lessons():
    grid=list(product(range(4),repeat=6))
    train={(x,y,z,(x+y)%4,(y+z)%4,(x+z)%4)for x,y,z in product(range(4),repeat=3)}
    assert len(train)==64 and len(set(grid)-train)==4032
    for i,j in combinations(range(6),2):
        assert set(Counter((u[i],u[j])for u in train).values())=={4}
    # For every coordinate and every possible relabelling, the relevant
    # vote is 16. The other five each put 4 on each candidate answer.
    for a in range(6):
        for f in permutations(range(4)):
            counts=Counter((k,u[k],f[u[a]])for u in train for k in range(6))
            for k,v,y in product(range(6),range(4),range(4)):
                assert counts[k,v,y]==(16*(y==f[v])if k==a else 4)
    print('64 demonstrations, 4032 held-out tuples, 144 single-coordinate rules verified.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    delayed();chain();spread();lessons()
