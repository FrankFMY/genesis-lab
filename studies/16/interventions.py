"""Interventions and false positives. Rational outputs, including thresholds."""
from fractions import Fraction as F
from collections import Counter, defaultdict
from math import comb, prod
from itertools import combinations
from functools import lru_cache
from classify import save
from certificate import parts


def L(d):
    return F(1,4)*(1-F(1,2**(d-1)))


def duel(x,y):
    a=x*(1-y)
    b=y*(1-x)
    return dict(pA=x,pB=y,Aonly=a,Bonly=b,tie=1-a-b,forcedA=(1+x-y)/2)


def match():
    # For equal q, equality of product j^j is an exact entropy comparison.
    smallest=[]
    for q in range(2,28):
        z=defaultdict(list)
        for t in parts(q):
            key=len(t)%2,sum(x*x for x in t),prod(x**x for x in t)
            z[key].append(t)
        matches=[(a,b) for v in z.values() for a,b in combinations(v,2) if len(a)!=len(b)]
        smallest.append(dict(q=q,partitions=sum(map(len,z.values())),matches=len(matches)))
        if matches:
            assert q==27 and len(matches)==1
    save("entropy_search",smallest)
    out=[]
    base=(1,)*9+(6,)*3, (2,)*9+(9,)
    for q,a,b in [(2,(1,1),(2,)),(9,(1,1,1,1,1,4),(2,2,2,3)),
                  (27,*base),(36,base[0]+(9,),base[1]+(9,)),
                  (54,*(tuple(2*i for i in t)for t in base)),
                  (72,*(tuple(2*i for i in t+(9,))for t in base))]:
        assert sum(a)==sum(b)==q
        def stat(p):
            return sum(x*x for x in p),prod(x**x for x in p)
        c,e=stat(a)
        C,E=stat(b)
        if q>=9:assert c==C and len(a)%2==len(b)%2
        if q>=27:assert e==E
        out.append(dict(q=q,A=' '.join(map(str,a)),B=' '.join(map(str,b)),dA=len(a),dB=len(b),
            collisionA=F(c,q*q),collisionB=F(C,q*q),entropyProductA=e,entropyProductB=E,
            **duel(L(len(a)),L(len(b)))))
    save('matched',out)


def repeat():
    # Replace the exhaustive sweep by t independent uniform button presses.
    # Average the mass of the unmarked outputs raised to power t over all markings.
    def emitted(p,t):
        q=sum(p)
        weights=Counter([0])
        for a in p:
            weights+=Counter({s+a:k for s,k in weights.items()})
        none=F(sum(k*s**t for s,k in weights.items()), (2**len(p))*q**t)
        return F(1,4)-none/2
    pairs=[((1,1,1,3),(2,2,2)),((1,1,1,1,1,4),(2,2,2,3)),
           ((1,1,7),(4,5)),((1,)*9+(6,)*3,(2,)*9+(9,))]
    rows=[]
    for p,r in pairs:
        assert sum(p)==sum(r)
        for t in [1,2,3,4,5,8,12,16,24,32,64,128,256]:
            rows.append(dict(A=' '.join(map(str,p)),B=' '.join(map(str,r)),q=sum(p),probes=t,
                         **duel(emitted(p,t),emitted(r,t))))
    save('sampling',rows)


def switches():
    a,b=L(2),L(1)
    rows=[]
    def add(name,x,y,M1,M2):
        rows.append(dict(test=name,menuA=M1,menuB=M2,**duel(x,y)))
    add("aligned",a,b,2,1)
    add("remap_before",b,a,1,2)
    add("remap_after",a,b,1,2)
    add("hide_future_context",a,b,1,1)
    add("same_tape_playback",b,b,1,1)
    add("vary_only_playback",F(7,8),F(3,4),1,1)
    add("both_sweep",0*F(1),0*F(1),2,1)
    add("inverted_gate",1-a,1-b,2,1)
    add("mixture",a,L(9)/3,2,'1 with probability 2/3 or 9 with 1/3')
    # Both supports per action are displayed. V touches all n, H the same two lamps.
    bridge=F(1,8)-F(1,128)
    add("original_cycle_pair",bridge,bridge,3,2)
    add("fresh_bits_independent_OR",F(7,32),F(3,16),2,1)
    add("fresh_bits_independent_OR_sham",F(7,64),F(3,16),1,1)
    add("fresh_bits_independent_fair",F(1,2)+a/2,F(1,2),2,1)
    # Both arms experience i.i.d. uniform output labels on every contact, even held.
    # With a common seed and q=2, both see the same first outcome and independent seconds.
    add("renew_offset_inside_preview",F(1,32),F(1,32),1,1)
    save('interventions',rows)


def stable():
    # Supplement: permanent independent lamp colours, two head bits.
    # A fresh uniform permutation of lamp names is shared within a visit.
    # Between visits each head persists with probability rho and is fair otherwise.
    rows=[]
    for q in [2,3,6,9,15,27,54]:
        for d in range(1,q+1):
            for rho in [F(0),F(1,2),F(9,10),F(99,100),F(1)]:
                def s(k,m):
                    u=F(comb(q-m,k),comb(q,k))
                    return 1-(1-rho)*u/(2*(1-rho*u)) if rho*u!=1 else F(1,2)
                # Same fixed lamp field for the two arms. The gate emits at rate
                # (1 + V - H)/2 on the realised final bits.
                diff=[s(d,m)-s(1,m) for m in range(q+1)]
                gain=sum(comb(q,m)*v for m,v in enumerate(diff))/2**q
                if rho==0:assert gain==L(d)
                if rho==1 or d==1:assert gain==0
                else: assert min(diff)>=0 and min(diff[1:-1])>0
                rows.append(dict(q=q,d=d,rho=rho,gap=gain,emission=(1+gain)/2,
                                 vs_one=F(1,2)+gain/4,balanced_gap=diff[q//2]))
    save('persistence',rows)
    # Nonrenewed uniform lamps fixed at birth and heads initially equal.
    # No relaxation. At time t, averaged probability that only V has fired.
    rows=[]
    for q in (2,6,9,27):
        for d in (2,q) if q>2 else (2,):
            for t in (1,2,3,5,10,20,50,100):
                f=sum(comb(q,m)*(F(q-m,q)**t - F(comb(q-m,d),comb(q,d))**t)
                      for m in range(q+1))/2**(q+1)
                if t==1:assert f==L(d)
                rows.append(dict(q=q,d=d,t=t,emission=f))
    save('no_refresh',rows)


if __name__=="__main__":
    match();switches();repeat();stable()
