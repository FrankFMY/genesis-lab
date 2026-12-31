"""Exact finite checks for Genesis 23. No tables, simulations or packages required."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
if not __debug__:raise SystemExit('Run without -O')
H=F(1,2)
def hit(x,s,p):return p if x==s else 1-p
def tv(v):
    assert sum(v.values())==1
    marg=lambda i,b:sum(p for t,p in v.items()if t[i]==b)
    return sum(abs(p-marg(0,x)*marg(1,z))for (x,z),p in v.items())/2
def passive():
    for b,c in product(range(2),repeat=2):
        a,both=Counter(),Counter()
        for s,x in product(range(2),repeat=2):
            u=H*hit(b,s,F(3,4))*hit(c,s,F(3,4))
            a[x]+=u*hit(x,s,F(3,4))
            both[x]+=u*(F((x==b)+(x==c),5)+F(3,10))
        assert a==both
        m=sum(a.values())
        w={(x,z):a[x]/m*(x==z)for x,z in product(range(2),repeat=2)}
        e={(x,z):F(3,10)*(x==z)+F((x==b)+(x==c),5)*(x!=z)for x,z in product(range(2),repeat=2)}
        assert tv(w)==(H if b!=c else F(21,50))
        assert tv(e)==(F(1,10) if b!=c else F(9,50))
    print('II-III: passive symmetry and conditional dependence verified')

def wiring():
    visible=Counter()
    r=[F(),F()]
    for s,b,c,w,e in product(range(2),repeat=5):
        val=H*hit(b,s,F(3,4))*hit(c,s,F(3,4))*hit(w,s,F(5,8))
        val*=H if b!=c else hit(e,s,F(2,3)if b==s else F(1))
        visible[b,c,w,e]+=val
        for i,k in enumerate([w,e]):r[i]+=val*(k==s)
    assert r==[F(5,8)]*2
    for (b,c,w,e),p in visible.items():assert p==visible[b,c,e,w]
    for tag in [0,1]:
        # Triples for a conflict. Every two-coordinate projection is uniform.
        for omit in range(3):
            u=Counter()
            for x,j,z in product(range(2),repeat=3):
                t=(x,j,z)
                u[t[:omit]+t[omit+1:]]+=F(1,4)*(z==x^j) if tag else F(1,8)
            assert all(p==F(1,4)for p in u.values())
    # Exact overlap for probing the same contact k times.
    for k in range(1,11):
        for unknown in (0,1):
            overlap=0
            for y in product(range(2),repeat=k):
                m=H*int(len(set(y))==1) if unknown else int(not any(y))
                overlap+=min(m,H**k)
            assert 1-overlap/2==1-H**(k+1-unknown)
    assert F(9,16)-F(17,32)==F(17,32)-H==F(1,32)
    assert F(1,32)*F(3,8)==F(3,256)
    print('IV-V: equal accuracies, visible symmetry, tag bounds and regret verified')

def envelope(d,p):
    bounds=[]
    for order in [[0,1,2],[2,1,0]]:
        left=1-p
        a=[0]*3
        for i in order:
            a[i]=min(left,d[i])
            left-=a[i]
        assert not left
        bounds.append(sum((d[i]-a[i])*(1-F(i,2))+a[i]*F(i,2)for i in order))
    return bounds

def unanimous():
    for weak in [True,False]:
        p,r=(F(3,4),F(7,8))if weak else (F(7,8),F(3,4))
        v=Counter()
        d=Counter()
        old=[]
        for fake in [0,1]:
            q=Counter()
            acc=0
            for s,l,x,z in product(range(2),repeat=4):
                # By symmetry condition on B=0. L drives the instrument.
                a=hit(l,0,p)*hit(x,l,r)*hit(z,l,r)*(hit(s,0,p) if fake else int(s==l))
                q[x,z]+=a
                acc+=a*(x==s)
                if not fake:d[x+z]+=a
            old.append(acc)
            if not fake:v=q
            assert v==q
        assert v[0,0]+v[0,1]==F(11,16)
        assert tv(v)==F(27 if weak else 7,128)
        assert all((v[x,1]>v[x,0])==(weak and x==1) for x in range(2))
        assert old==[r,F(19 if weak else 41,32 if weak else 64)]
        bounds=envelope(d,p)
        assert bounds==([F(7,16),F(57,64)]if weak else [F(9,16),F(13,16)])
        print('VI:', 'weak' if weak else 'strong', 'sharp first-report interval',*bounds)
    # The old-only and 3:1 two-world games, with known context and roles.
    for w,prob,value in [(F(1),F(4,9),F(5,72)),(F(3,4),F(4,27),F(23,864))]:
        secure=F(3,4)
        gain=w*F(7,8)+(1-w)*H-secure
        loss=secure-w*F(19,32)-(1-w)*H
        assert prob==gain/(gain+loss)
        assert gain*(1-prob)==loss*prob==value
        print('VI: old weight',w,'robust W probability',prob,'minimax regret',value)

if __name__=='__main__':
    passive()
    wiring()
    unanimous()
