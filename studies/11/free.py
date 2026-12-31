"""E and F. A microscopic identity, free homogeneous evolution, and two frozen random ensembles."""
from model import *
import numpy as np
B=(0,1)
def local(f,l,c,r):return (f>>(4*l+2*c+r))&1
def check(f,g,b,c):
    return all(local(f,x,local(f,a,b,c),local(g,b,c,y))==x^a^y for x,a,y in product(B,repeat=3))
def classify():
    out=[]
    for f,g in product(range(256),repeat=2):
        mask=sum(1<<(2*b+c) for b,c in product(B,repeat=2) if check(f,g,b,c))
        if mask:out.append(dict(f=f,g=g,mask=mask,states=mask.bit_count()))
    return out
@lru_cache(None)
def reverse(f):
    return sum(local(f,r,c,l)<<(4*l+2*c+r) for l,c,r in product(B,repeat=3))
def counts(cyc):
    n=len(cyc)
    Q=[z&1 for z in cyc];Y=[z>>3&1 for z in cyc];U=[z>>1&1 for z in cyc]
    data=[(Q[i-1],Y[i-1],Q[i],Y[i],U[(i+1)%n]) for i in range(n)]
    assert all(u==a^b^q for a,b,q,y,u in data)
    def best(*keys):
        c=defaultdict(lambda:[0,0])
        for i,row in enumerate(data):
            c[tuple(row[j] if j>=0 else Y[(i+j)%n] for j in keys)][row[3]]+=1
        return sum(max(v) for v in c.values())
    trio=Counter(d[:3] for d in data)
    hit=sum(y==u for a,b,q,y,u in data)
    both=sum(u==1 for u in U)
    stats=dict(period=n,support=len(trio),least=min(trio.values()) if len(trio)==8 else 0,correct=hit,q=best(2),qy=best(2,1),qq=best(2,0),yy=best(-1,-2),oracle=best(0,1,2),ones=both,yones=sum(Y),switches=n-hit)
    stats['strict']=int(len(trio)==8 and hit>max(stats['qy'],stats['qq'],stats['q']))
    # Rerandomizing the phase of the remembered relation preserves its one-time marginal.
    num=sum(x^y for x,y in zip(Q,Y))
    stats['shift_num']=num*num+(n-num)**2
    return stats
def trajectory(rules,initial):
    n=len(rules)
    def move(z):
        x=(z<<1)|(z>>(n-1))|((z&1)<<(n+1))
        # lookup order of bits in x>>i is left (LSB), center, right (MSB)
        return sum(((f>>((x>>i)&7))&1)<<i for i,f in enumerate(rev))
    rev=[reverse(f) for f in rules]
    return loop(initial,move)
def sample(seed,N=10**6,n=24):
    rng=np.random.default_rng(seed);events=[]
    for start in range(0,N,10000):
        a=rng.integers(0,256,(10000,n),dtype=np.uint8)
        x=rng.integers(0,1<<n,10000,dtype=np.int64)
        for sign in [1,-1]:
            # Both inner truth tables happen to be reflection symmetric.
            pos=np.nonzero(((a==105)|(a==150))&(np.roll(a,-sign,axis=1)==150))
            for j,u in zip(*pos):
                ix=[(int(u)+(i-1)*sign)%n for i in range(n)]
                rules=[int(a[j,i]) if sign==1 else reverse(int(a[j,i])) for i in ix]
                z=sum((int(x[j])>>k&1)<<i for i,k in enumerate(ix))
                tail,cyc=trajectory(rules,z)
                c=counts(cyc)
                events.append(dict(seed=seed,trial=start+int(j),site=int(u),direction=sign,rule=rules[1],rules=' '.join(map(str,rules)),initial=z,first=cyc[0],transient=len(tail),**c))
    return events
def hom(n):
    # For a uniform seed the probability of agreement of two linear cells is 1 if their
    # coefficient rows coincide, otherwise 1/2. Propagate rows (rule 150 is symmetric).
    u=1
    for _ in range(32):u=step(u,150,n)
    v=step(u,150,n)
    return dict(n=n,rankrow=u,relation=u^rot(u,3,n),next_relation=v^rot(v,3,n),constant=int(u==rot(u,3,n)),hit_percent=(100 if u^rot(u,3,n)==v^rot(v,3,n) else 50))
if __name__=='__main__':
    pairs=classify();write('local_pairs.csv',pairs)
    assert [(r['f'],r['g']) for r in pairs if r['states']==4]==[(105,150),(150,150)]
    write('uniform.csv',(hom(n) for n in range(4,129)))
    for i,seed in enumerate([535353676,391140762]):
        a=sample(seed);write(f'free{i}.csv',a)
        print(i,len(a),len(set(r['trial'] for r in a)),Counter(r['support'] for r in a),sum(r['strict'] for r in a),max(r['period'] for r in a),len(set(r['trial'] for r in a if r['strict'])))
        print(sorted((r for r in a if r['strict']),key=lambda r:-r['period'])[:1])
