"""Stationary coincidence probabilities and exact design calculations."""
from common import F,dec,save
from itertools import product
from math import comb
from collections import Counter
from functools import lru_cache

@lru_cache(None)
def harmonic(p,m):
    # Four probabilities ((1-p)/2,(1-p)/2,p/2,p/2) up to reordering.
    u,v=p.numerator,p.denominator
    weight=Counter()
    for k in range(m+1):
        a=comb(m,k)*u**k*(v-u)**(m-k)
        if not a:continue
        for i in range(k+1):
            b=a*comb(k,i)
            for j in range(m-k+1):
                q=i*i+(k-i)**2+j*j+(m-k-j)**2
                weight[q]+=b*comb(m-k,j)
    den=(2*v)**m
    assert sum(weight.values())==den
    pop=(p*p+(1-p)**2)/2
    assert F(sum(k*c for k,c in weight.items()),den*m*m)==pop+(1-pop)/m
    return F(den,m*m)/sum(F(c,q) for q,c in weight.items())
def stationary():
    for name,p,r in [('main',F(0),F(2,5)),('passive',F(0),F(0)),('one',F(0),F(1,5)),
                     ('redraw',F(3,8),F(2,5)),('shaking',F(1,2),F(2,5)),('perfect_copy',F(0),F(1))]:
        for m in (1,2,8,32,64):
            a=harmonic(p,m);b=harmonic(r,m)
            yield dict(mode=name,capacity=m,H_W=dec(a),H_E=dec(b),W=dec(a/(a+b)))
def mass(p):
    for x in (0,1):yield x,p if x else 1-p
def law(swap=False):
    # Latent joint law of both potential first readings, before a request.
    out=Counter()
    for s,b,c,w,e in product((0,1),repeat=5):
        a=F(1,2)
        for x in [b,c]:a*=F(3,4) if x==s else F(1,4)
        g,h=(e,w) if swap else (w,e)
        a*=F(5,8) if g==s else F(3,8)
        if b!=c:a/=2
        elif b!=s:a*=int(h==s)
        else:a*=F(2,3) if h==s else F(1,3)
        out[s,b,c,w,e]+=a
    assert sum(out.values())==1
    return out
def latent():
    p=law();q=law(True)
    for b,c,w,e in product((0,1),repeat=4):
        t=b,c,w,e
        a=p[(0,)+t]+p[(1,)+t]
        assert a==q[(0,)+t]+q[(1,)+t] and a
        yield dict(B=b,C=c,W=w,E=e,visible=str(a),S1_normal=str(p[(1,)+t]/a),S1_swapped=str(q[(1,)+t]/a))
def tables():
    for d,tag,op in product([0,1],['W','E','N'],['off','on','pilot']):
        mu=F(1,5) if not d and tag!='N' else F(0)
        rho=F(0) if op=='off' else F(1,8) if tag=='N' else F(d*(tag=='E'))
        v=[]
        for x,j,z in product((0,1),repeat=3):
            sign=(-1)**((j+z) if op=='pilot' and tag=='E' else (x+j+z))
            v.append((1+(-1)**x*mu)*(1+rho*sign)/8)
        assert sum(v)==1
        yield dict(conflict=d,role=tag,operation=op,**{'p'+str(i):str(x) for i,x in enumerate(v)},
                   collision=str(sum(x*x for x in v)))
def bounds():
    for n in range(13):
        yield dict(queries=n,passive=F(1,2),known=1-F(1,2**(n+1)),
                   flipped=1-F(1,2**n) if n else F(1,2),swapped_late=F(1,2))
if __name__=='__main__':
    for name,f in [('stationary',stationary),('latent',latent),('exact_cells',tables),('limits',bounds)]:
        save(name,f())
