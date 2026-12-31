"""Small, self-contained rational certificate for arbitrary real output gates.
Python 3.10+ standard library. No data, simulator, CSV or third-party imports.
"""
from collections import Counter
from itertools import permutations, product
from fractions import Fraction as F
from math import comb

PAIRS = list(product((0, 1), repeat=2))


def parts(n, least=1):
    if n == 0:
        yield ()
    for k in range(least, n+1):
        for p in parts(n-k,k):
            yield (k,) + p


def small_words():
    for q in range(2, 5):
        for p in parts(q):
            labels = tuple(i for i, size in enumerate(p) for _ in range(size))
            yield len(p), sorted(set(permutations(labels)))


def play(rule, word, initial):
    h, *lamps = initial
    for i in word:
        h, lamps[i] = rule[h,lamps[i]]
    return h


def law(rule,d,words,shared):
    live = [0]*4
    sham = [0]*4
    for w in words:
        held = (w[0],)*len(w)
        ends = [(play(rule,w,x), play(rule,held,x))
                for x in product((0,1), repeat=d+1)]
        if shared:
            for a,b in ends:
                live[2*a+b] += 1
                sham[3*a] += 1
        else:
            # Enumerate all pairs of initial microstates for each fixed word.
            for (a,_),(v,b) in product(ends,repeat=2):
                live[2*a+b] += 1
                sham[2*a+v] += 1
    return live,sham


def minus(a,b):
    return [x*sum(b)-y*sum(a) for x,y in zip(a,b)]


def rank(rows):
    # All rows annihilate the constant gate. Integer elimination needs no division.
    basis = {}
    for row in rows:
        a = row[:]
        assert sum(a)==0
        for j in range(4):
            if a[j]==0:
                continue
            if j not in basis:
                basis[j]=a
                break
            b = basis[j]
            a = [z*b[j]-t*a[j] for z,t in zip(a,b)]
    return len(basis)


def predicted(rule,shared):
    for b,t in PAIRS:
        c=1-b
        if (all(rule[b,j][0]==b for j in (0,1)) and rule[c,t][0]==b and
                rule[c,1-t]==(c,1-t)):
            return 'latch',b
        if shared and all(rule[h,j]==(b if j==t else 1-h,j) for h,j in PAIRS):
            return 'toggle',b
    return 'none',None


def classify(rule,shared,cases):
    rep={}
    equations=[]
    for d,words in cases:
        L,S=law(rule,d,words,shared)
        equations += [minus(L,rep.setdefault(d,L)),minus(S,rep[1])]
    k=rank(equations)
    # Strict increase requires each contrast separately to be nonzero.
    for d in range(1,4):
        if rank(equations + [minus(rep[d+1],rep[d])])==k:
            return 'none',None
    # Compare the computed equality space with the analytic description.
    for b in (0,1):
        z=2*b+1-b
        y=3-z
        diagonal=[1,0,0,-1]
        contrast=[0]*4
        contrast[z]=1
        contrast[0]=-1
        for name,factor in [('latch',1),('toggle',3)]:
            if name=='toggle' and not shared:
                continue
            eq=[diagonal]
            if not shared or name=='toggle':
                more=[0]*4
                more[z],more[y],more[0]=1,factor,-1-factor
                eq.append(more)
            if rank(eq)!=k or rank(equations+eq)!=k:
                continue
            # This tests the live slope for each admissible real-valued gate.
            def fits(d):
                a,base=rep[d],rep[1]
                row=[4*factor*2**(d-1)*r-(2**(d-1)-1)*sum(a)*sum(base)*s
                     for r,s in zip(minus(a,base),contrast)]
                return rank(eq+[row])==k
            if all(fits(d) for d in rep):
                return name,b
    raise AssertionError("Unexpected surviving equality space")


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    cases=sorted(small_words(),key=lambda x:x[0])
    for shared in (True,False):
        counts=Counter()
        for images in product(PAIRS, repeat=4):
            rule=dict(zip(PAIRS,images))
            result=classify(rule,shared,cases)
            assert result==predicted(rule,shared)
            counts[result[0]]+=1
        print("Shared" if shared else "Independent", dict(counts))
        assert counts['latch']==32 and counts['toggle']==4*shared
        assert counts['none']==224-4*shared
    print("All 256 local tables checked for each initialisation, through four buttons.")
    # Identity used by the toggle branch for any fixed number of neutral contacts.
    for q in range(2,31):
        for k in range(q):
            r=q-k
            odd=sum(comb(q-t-1,r-1) for t in range(1,k+1,2))
            even=sum(comb(q-t-1,r-1) for t in range(2,k+1,2))
            assert F(odd+even,comb(q,k))==F(k,q)
    print("Finite checks passed. See REVIEW.md for the arbitrary-size argument.")


if __name__=="__main__":
    main()
