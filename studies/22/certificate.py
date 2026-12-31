"""Deterministic checks. Run with plain Python, no CSV or imports from Genesis."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations,product,combinations

if not __debug__:raise SystemExit('Run without -O')
Q=range(4)
def pairs(x,y,z,a=0,b=0,c=0):return x,y,z,(x+y+a)%4,(y+z+b)%4,(x+z+c)%4
def scores(rows,x,labels):
    c=Counter()
    for r,l in zip(rows,labels,strict=True):c[l]+=sum(u==v for u,v in zip(r,x))
    return [c[v] for v in Q]

def lesson():
    data=list(product(Q,repeat=3))
    batches=[[pairs(*abc,*g) for abc in data] for g in data]
    assert len(set(sum(batches,[])))==4096
    for b in batches:
        for i,j in combinations(range(6),2):
            assert set(Counter((r[i],r[j]) for r in b).values())=={4}
    rows=batches[0]
    x=(0,0,0,0,0,1)
    labels=[r[0] for r in rows]
    assert x not in rows and scores(rows,x,labels)==[36,20,20,20]
    for r in [(0,0,0,0,0,0),(0,0,1,0,1,1)]:labels[rows.index(r)]=1
    assert scores(rows,x,labels)==[27,29,20,20]
    assert 16-2*6>0
    rules=[[p[r[i]] for r in rows]for i in range(6)for p in permutations(Q)]
    dist=lambda a,b:sum(x!=y for x,y in zip(a,b))
    assert min(dist(a,b) for a,b in combinations(rules,2))==32
    # Row counts are 16, so replacing all 0 labels by 1 lies exactly midway.
    middle=[1 if r[0]==0 else r[0] for r in rows]
    d=sorted(dist(middle,b)for b in rules)
    assert d[0:2]==[16,16]
    print('64 disjoint balanced batches. Raw margin 16, two-error failure, structured radius 15.')

def two_views():
    # Build the actual accepted neighbour law on each governing feature.
    valid=set(tuple(pairs(*abc,*g))for g in product(Q,repeat=3)
              if g not in [(0,0,0),(1,0,0)] for abc in product(Q,repeat=3))
    for j in range(6):
        joint=Counter()
        for i,shift in product(range(6),[1,2,3]):
            a=Counter()
            for x in valid:
                y=list(x);y[i]=(y[i]+shift)%4
                if tuple(y) in valid:a[x[j],y[j]]+=1
            n=sum(a.values());assert n
            for k,v in a.items():joint[k]+=F(v,18*n)
        assert all(joint[a,b]==(F(5,24)if a==b else F(1,72))for a,b in product(Q,repeat=2))
        assert sum(abs(p-F(1,16))for p in joint.values())/2==F(7,12)
        for f in permutations(Q):
            assert all(joint[a,b]==joint[f[a],f[b]] for a,b in product(Q,repeat=2))
    print('Intact and recoded pairs have identical laws. Distance from independent draws 7/12.')

def regret():
    good=[F(19,28),F(13,28),F(10,28)]
    bad=[F(3,28),F(13,28),F(10,28)]
    def loss(a,b):
        return max(a)-sum(x*y for x,y in zip(a,b,strict=True))
    mix=[F(3,8),F(5,8),0]
    assert loss(good,mix)==loss(bad,mix)==F(15,112)
    # A matching lower certificate uses the least favourable prior.
    bounds=[F(5,8)*loss(good,x)+F(3,8)*loss(bad,x)for x in permutations([1,0,0])]
    assert min(bounds)==F(15,112)
    for d in [0,1,2,3]:
        assert all(((i+d)%4%2!=i%2)==(d%2==1)for i in Q)
    print('Sharp worst-case accuracy regret 15/112 for known roles and certain erasure.')

def trade():
    for w in permutations([4,2,1]):
        for h in range(9):
            b=[8-h,0,0]
            m=[[b[j]+(i==j)*[h,8,8][j] for j in range(3)] for i in range(3)]
            scores=[]
            for a in range(3):
                s=0
                for j in range(3):
                    for z,y in product(Q,repeat=2):
                        v=[8+(4*(z==y)-1)*row[j]for row in m]
                        s+=w[j]*max(0,3*v[a]-sum(v))
                scores.append(s)
            gain=[w[0]*h,w[1]*8,w[2]*8]
            assert scores==[12*(sum(gain)+g)for g in gain]
    assert 1-(1-F(1,4))**2>F(1,2)**2 and F(1,4)<F(1,2)
    print('All 54 clean transfer tables and a collision ranking reversal passed.')
if __name__=='__main__':lesson();two_views();regret();trade()
