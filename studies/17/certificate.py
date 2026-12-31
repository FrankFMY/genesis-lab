"""Standalone, standard library only. Does not read data or import the simulator."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb


def local_count():
    # m=4. Sum over labelled sequences once, pooling those with equal voltage.
    # Enumerate provisional labels and BOTH threshold draws literally.
    m=4
    for invert in range(2):
        hit=total=0
        for f in product((-1,1),repeat=4):
            self=(invert,3-invert)
            other=range(4)
            def voltages(inputs):
                return Counter(sum(f[x] for x in seq)for seq in product(inputs,repeat=m))
            for a,x in voltages(self).items():
                for b,y in voltages(other).items():
                    for g,v,h1,h2 in product((-1,1),(a,b),range(2*m),range(4*m)):
                        hidden=1 if h1<m+g*v else -1
                        if h2<2*m+g*hidden*(a-b):
                            hit+=x*y
                        total+=x*y
        assert Q(hit,total)==Q(67,128)
    print("Both motor encodings, balanced literal updates",Q(hit,total))


def mask_count():
    # Explicit labelled port histories. Average over choices of retained coordinates.
    # Two independent fair user and source bits per visit.
    for extra in ('','X','other','twice'):
        scores=[]
        for tag in (0,1):
            episodes=[]
            for u,x in product(range(2),repeat=2):
                left,right=(u,x) if tag==0 else (x,u)
                out=(u,left,right,left)
                out+=dict(X=(x,),other=(right,),twice=(right,right))[extra] if extra else ()
                episodes.append(out)
            agreements=total=0
            for mask in product((0,1),repeat=len(out)):
                for first,second in product(episodes,repeat=2):
                    agreements+=all(not v or i==j for v,i,j in zip(mask,first,second))
                    total+=1
            scores.append(Q(agreements,total))
        p=Q(1,2)+Q(3,32)*(scores[0]-scores[1])
        assert p=={'':Q(515,1024),'X':Q(1,2),'other':Q(1,2),'twice':Q(1021,2048)}[extra]
        print('Uniform masks',extra or 'four',p)
    a=[Q(1),Q(1,2),Q(1,8),Q(1,16)]
    b=[Q(1),Q(1,4),Q(1,4),Q(1,16)]
    for w,target in ((a,571),(b,531)):
        assert sum(x*x for x in w)/4-(sum(w)/4)**2==Q(target,4096)
    assert Q(571,4096)/(4*4*Q(3,8))<Q(1,32)


def small_tail():
    # D ~ Bin(m,1/2), B ~ Bin(m,3/4), J ~ Bin(m,1/4), independent.
    # Check P(D+J <= u) < P(D <= u)/2 + P(B <= u) with denominator 8^m.
    for m in range(1,128):
        d=[comb(m,i) for i in range(m+1)]
        b=[3**i*k for i,k in enumerate(d)]
        gap=0
        for u in range(m+1):
            gap+=d[u]*(4**m//2)+b[u]*2**m-sum(d[i]*b[m-u+i] for i in range(u+1))
            assert gap>0,(m,u)
    print("All 8255 integer CDF comparisons through 127 passed.")


def identifiability():
    # Known private-flip sequence, but independent unknown fixed coding per tag.
    for m in range(1,7):
        for f in (Q(0),Q(1,4),Q(1,2),Q(1)):
            law=[Counter(),Counter()]
            for flips in product((0,1),repeat=m):
                weight=f**sum(flips)*(1-f)**(m-sum(flips))/4
                for a,b in product((0,1),repeat=2):
                    live=tuple(i^a for i in flips)
                    dummy=(b,)*m
                    law[0][flips,live,dummy]+=weight
                    law[1][flips,dummy,live]+=weight
            best=sum(max(law[0][k],law[1][k])for k in set(law[0])|set(law[1]))/2
            assert best==1-(f**m+(1-f)**m)/2
    print('Private interventions and optimal decoding passed.')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    local_count()
    mask_count()
    small_tail()
    identifiability()
    print('Read REVIEW.md for the arbitrary-length arguments.')
