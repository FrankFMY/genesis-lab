"""Exact stationary calculations, diagnostic bounds, a wiring census, and bias tests."""
from functools import lru_cache
from math import comb
from itertools import product
from common import F,save
from collections import Counter

def dec(v):return '%.12f'%float(v)
@lru_cache(None)
def law(m,contexts=2,success=F(1,2)):
    # Draw independently from the per-visit invariant distribution.
    # A sign convention reversal changes A-m to its negative only.
    row=Counter()
    for a in range(2*m+1):
        row[(a-m)**2]+=comb(2*m,a)*success**a*(1-success)**(2*m-a)
    totals={0:F(1)}
    for _ in range(contexts):
        v=Counter()
        for x,s in totals.items():
            for y,t in row.items():v[x+y]+=s*t
        totals=v
    assert sum(totals.values())==1
    return {1+F(k,contexts*m*m):v for k,v in totals.items()}

def harmonic(probs):
    return 1/sum(v/r for r,v in probs.items())

def steady():
    for m in (1,2,4,8,16,32):
        u=law(m);r=harmonic(u)
        avg=sum(v*k for k,v in u.items())
        assert avg==1+F(1,2*m)
        auto=2/(2+r)
        balanced=sum(v*2/(2+k)for k,v in u.items())
        assert auto>=balanced
        yield dict(slots=m,mean_rate=dec(avg),effective=dec(r),KR=dec(auto),
            KS=dec(F(2,3)),SR=dec(1/(1+r)),free=dec(2/(2+3*r)),
            balanced=dec(balanced),mirror=dec(avg/(avg+2)),
            split=dec(1/(1+harmonic(law(2*m,1)))),
            exact=auto if m<=8 else 'see theory.py')

def prediction():
    h=harmonic(law(8))
    noisy=harmonic(law(8,2,F(3,4)))
    for mode,gain0,gain1,rate in [
        ('replicate',1,0,2/(2+h)),('hidden',0,0,F(1,2)),
        ('extra_bit',1,0,2/(2+harmonic(law(8,4)))),
        ('rare',F(63,1024),F(1,4),2/(2+noisy)),
        ('common',1,F(1,4),2/(2+noisy))]:
        yield dict(mode=mode,gain0=gain0,gain1=gain1,choose0=dec(rate))

def diagnostic():
    for n in range(0,21):
        # Posterior optimal decision with an unknown fixed sign or iid products.
        yield dict(n=n,blocked=F(1,2),unknown_sign=1-F(1,2**n) if n else F(1,2),
                   known_sign=1-F(1,2**(n+1)))

def wires():
    # A table f(x,y) defines one replay pulse sign. Both reads use the same f.
    # Fully learned population probabilities. Context z is shared across reads.
    for f in product((-1,1),repeat=4):
        def rate(mode):
            values=[]
            for z in (-1,1):
                data=[]
                for x,v in product((-1,1),repeat=2):
                    y={'K':x*z,'S':z,'R':v}[mode]
                    data.append(f[2*int(x>0)+int(y>0)])
                values.append(F(sum(data),4)**2)
            return 1+sum(values)/2
        k,s,r=map(rate,['K','S','R'])
        for mirror in (0,1):
            p=k/(k+r);q=k/(k+s)
            if mirror:p=1-p;q=1-q
            yield dict(wire=''.join('+' if x>0 else '-' for x in f),mirror=mirror,
                rateK=k,rateS=s,rateR=r,KR=p,KS=q,passes=int(min(p,q)>F(1,2)))

def private_law():
    for i in range(50,101):
        a=F(i,100)
        pi=a*a/(a*a+(1-a)**2)
        v=4*pi*(1-pi)
        s=F(3,2);r=1+v/2
        yield dict(reliability=a,posterior=pi,agree_gain=v,conflict_gain=1,
                   conflict_over_agree=s/(s+r),conflict_over_noise=s/(s+1),
                   agree_over_noise=r/(r+1),agree_frequency=a*a+(1-a)**2)

def isolate():
    for p in (F(1,64),F(1,16),F(1,8),F(1,4),F(1,2)):
        gain=4*p*(1-p)
        link=1+gain/2
        yield dict(hint_one=p,gain=gain,other_gain=F(1,4),
                   echo=F(8,13),linked=link/(link+F(9,8)))

if __name__=='__main__':
    save('stationary',steady());save('predicted',prediction())
    save('diagnostic',diagnostic());save('wiring',wires())
    save('private_law',private_law());save('rarity',isolate())
