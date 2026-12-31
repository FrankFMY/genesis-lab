"""One continuous stream. A suspended learner receives only readouts."""
import random
from itertools import combinations
# Generate a small grammar. Normalize predicates to their truth tables (phase, recent actions).
def rule(mask,value,p,j):
    return sum(1<<(64*r+x) for r in range(6) for x in range(64)
               if (x&mask)==value and r%p==j)
def predicates():
    forms={}
    for d,periods in [(0,[1,2,3]),(1,[1,2,3]),(2,[1]),(3,[1]),(6,[1])]:
        for bits in combinations(range(6),d):
            m=sum(1<<b for b in bits)
            for v in range(64):
                if v&~m:continue
                for p in periods:
                    for j in range(p):
                        forms.setdefault(rule(m,v,p,j),(m,v,p,j))
    return forms
FORMS=predicates()
KEYS=[(0,'none')]+[(a,s) for a in FORMS for s in ('world','meter')]
ALL=(1<<len(KEYS))-1
P=[sum(1<<i for i,(a,s) in enumerate(KEYS) if a>>b&1) for b in range(384)]
WORLD=sum(1<<i for i,(_,s) in enumerate(KEYS) if s=='world')
def maskat(t,x):return P[t%6*64+(x&63)]

class Version:
    # Each bit means at least one permissible starting date. Pre-change pool is separate.
    def __init__(self):
        self.fresh=1
        self.spent=0
        self.wait=0
    def step(self,t,x,y,z=None):
        a,b=self.fresh,self.spent
        m=maskat(t,x)
        if t<=32 and self.wait<=1:
            if self.wait==0:a|=ALL^1
            else:b|=ALL^1
        self.wait+=y
        if z==1:self.wait=2
        ok=m if y else ALL^m
        self.fresh=a&ok
        self.spent=(b&ok)|(a&~ok)
        if z is not None:self.ref(t,x,z)
    def ref(self,t,x,z):
        m=WORLD&maskat(t,x)
        good=m if z else ALL^m
        self.fresh&=good
        self.spent&=good
        if z:self.wait=2
    def current(self,t):
        if t<32 and self.wait<=1:return self.fresh|self.spent|(ALL^1)
        return self.fresh|self.spent

def choose(x,t,S,rng,depth):
    # Score the endpoint of every short imaginary path. Replan after one step.
    n=S.bit_count()
    if n<=1:return rng.randrange(2)
    best=0
    actions=set()
    for d in range(1,depth+1):
        for w in range(1<<d):
            m=(maskat(t+d-1,(x<<d)|w)&S).bit_count()
            gain=min(m,n-m)/d
            if gain>best:best=gain;actions=set()
            if gain==best:actions.add(w>>(d-1))
    return rng.choice(sorted(actions))

def cycle6():
    # Prefer-one construction, with five overlap bits supplied by rotation.
    a=[0]*6;seen={0};x=0
    for _ in range(63):
        x=(x<<1)&63
        if x+1 not in seen:x+=1
        seen.add(x);a.append(x&1)
    assert len(seen)==64
    return tuple(a[:64])
CYCLE=cycle6()
WARM=(0,0,0,1,0,1,1,1,0,0)
def learn(kind,seed,slots=6,depth=4):
    rng=random.Random(seed)
    baseline={}
    x=0
    for i,action in enumerate(WARM):
        x=(x*2+action)&63
        y=yield ('move',action)
        if i>=2:baseline[x&7]=y
    assert len(baseline)==8
    phase=rng.randrange(64)
    sign=rng.randrange(2)
    v=Version()
    checks=0
    rows=[]
    for t in range(1,97):
        S=v.current(t-1)
        if kind.startswith('target'):a=choose(x,t,S,rng,depth)
        elif kind.startswith('cycle'):a=CYCLE[(t+phase)%64]^sign
        else:a=rng.randrange(2)
        x=(x*2+a)&63
        base=baseline[x&7]
        y=(yield ('move',a))^base
        v.step(t,x,y)
        S=v.current(t)
        split=S&WORLD&maskat(t,x)
        take=bool(split and S^split)
        if kind.endswith('fixed'):take=(t%16==0)
        if kind.endswith('none'):take=False
        z=None
        if take and checks<slots:
            z=(yield ('read',0))^base
            v.ref(t,x,z)
            checks+=1
        S=v.current(t)
        rows.append((a,y,z,S,checks))
    return rows
