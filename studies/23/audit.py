"""Second implementation of complete primary histories and exact readouts."""
from common import read,HERE
MASK=(1<<64)-1
seeds=list(map(int,(HERE/'seeds.txt').read_text().split()))

class Stream:
    """Reference MT19937-64 stream matching the C++ standard engine."""
    def __init__(self,x):
        self.v=[x]
        for j in range(1,312):
            x=(6364136223846793005*(x^(x>>62))+j)&MASK
            self.v.append(x)
        self.at=0
    def __call__(self,n=None):
        a=self.v
        while True:
            i=self.at
            y=(a[i]&0xffffffff80000000)|(a[(i+1)%312]&0x7fffffff)
            x=a[(i+156)%312]^(y>>1)^(0xb5026f5aa96619e9 if y&1 else 0)
            a[i]=x;self.at=(i+1)%312
            x^=(x>>29)&0x5555555555555555
            x^=(x<<17)&0x71d67fffeda60000
            x^=(x<<37)&0xfff7eee000000000
            x^=x>>43
            if n is None:return x
            if x>=(1<<64)%n:return x%n


from collections import Counter,deque
from fractions import Fraction as F
from itertools import product

def perm(g,n):
    x=list(range(n))
    for i in range(n):
        j=g(i+1);x[i],x[j]=x[j],x[i]
    return x

from collections import defaultdict

def streams(seed):
    root=Stream(seeds[seed-1])
    return [Stream(root())for _ in range(5)]

def score(q,n,m):
    bins=Counter(q)
    return n*sum(x*x for x in bins.values())+m*m-len(q)**2

def dependence(q):
    if not q:return F()
    x,z=map(Counter,zip(*(divmod(s,2)for s in q)))
    n=len(q)
    return sum(abs(F(q.count(2*i+j),n)-F(x[i]*z[j],n*n)) for i,j in product(range(2),repeat=2))/2

def choose(a,x,tv=False):
    if not a(4):return a(3)
    v=[dependence(q)if tv else -score(q,8,256)for q in x]
    tops=[i for i,w in enumerate(v)if w==max(v)]
    return tops[a(6)*len(tops)//6]

def predict(q,k,tie):
    p=q.count(k+1)-q.count(k)
    return int(p>0) if p else tie(2)

def two(first):
    cfg,e,act,tie,_=streams(1 if first else 3)
    motor=cfg(2)
    if first:bc,yc=cfg(2),cfg(2)
    code=[cfg(2 if first else 4)for _ in range(2)]
    bank=[deque(maxlen=64)for _ in range(2)]
    for i in range(8192 if first else 6144):
        v=e()
        s=v&1
        b=s^(v>>1&3==0)
        weights=[score(q,8 if first else 4,64) for q in bank]
        a=int(act(sum(weights))>=weights[0])
        role=a^motor^(i//2048 in ([1,2]if first else [1]))
        q=bank[a]
        if first:
            x=b^(v>>6&15>=11) if role else b^(v>>10&15>=11)if i//2048==2 else s^(v>>3&7==0)
            y=s^(v>>14&3==0)
            key=4*(b^bc)+2*(x^code[a])
            pred=predict(q,key,tie)^yc
            msg=key+(y^yc)
            yield (i,a,msg,role,b,x,y,s,pred)
        else:
            c=s^(v>>3&3==0)
            j=e(5)
            x=[b,c,v>>9&1][min(j,2)] if role else s^(v>>5&3==0)
            z=x^(role and j<2)
            msg=(2*x+z)^code[a]
            yield (i,a,msg,role,b,c,x,z,s,int(b+c+x>=2))
        q.append(msg)

def layout(g,n=4):
    return perm(g,3),[g(n)for _ in range(3)],g(4)

def optional():
    g,e,a,_,_=streams(5)
    roles,codes,mask=layout(g)
    q=defaultdict(lambda:deque(maxlen=128))
    for i in range(1,16385):
        v=e()
        s=v&1
        b=s^(v>>1&3==0)
        c=s^(v>>3&3==0)
        adr=2*b+c^mask
        u=choose(a,[q[adr,t]for t in range(3)],True)
        k=roles[u]
        j,f=e(5),e(25)
        x=[s^(v>>5&3==0),[b,c,v>>7&1][min(2,j)],v>>8&1][k]
        z=x^[False,j<2,f==0][k]
        msg=2*x+z^codes[u]
        q[adr,u].append(msg)
        yield (i,adr,u,msg,k,b,c,x,z,s,(v>>8&1)^(v>>11&7>=5),b if k==2 else int(x+b+c>=2),x if k==2 else v>>9&1)

def triples(voluntary):
    g,e,a,op,_=streams(7 if voluntary else 6)
    roles,codes,mask=layout(g,8)
    live=g(2)
    q=defaultdict(lambda:deque(maxlen=256))
    for _ in range(32768):
        v,j=e(),e(3)
        s=v&1
        b=s^(v>>1&3==0)
        c=s^(v>>3&3==0)
        adr=2*b+c^mask
        t=choose(a,[q[adr,m]for m in range(3)])
        k=roles[t]
        h=(b if v>>8&1 else c)if b!=c else s^(b==s and j==0)
        x=[s^(v>>5&7>=5),h,v>>9&1][k]
        if voluntary:
            p,r=[score(q[adr,t,u],8,256)for u in (0,1)]
            if op(4)==0:m=op(2)
            else:
                y=op(6)
                m=int(y<3 if p==r else r>p)
        else:m=live
        tag=v>>15&1
        seen=tag if live==m else v>>17&1
        z=x^seen if ((k==1 and b!=c) or (k==2 and v>>18&15<2)) else (v>>16&1)
        msg=(4*x+2*tag+z)^codes[t]
        q[adr,t].append(msg)
        if voluntary:q[adr,t,m].append(msg)
        yield 8*(2*t+m if voluntary else t)+msg

def consensus():
    g,e,a,tie,_=streams(8)
    roles,codes,mask=layout(g)
    q=defaultdict(lambda:deque(maxlen=256))
    for i in range(49152):
        v=e()
        b=v&1
        ctx=i%2
        weak=ctx^(i//16384==1)
        s=b^(v>>1&7<1+weak)
        adr=2*ctx+b^mask
        t=choose(a,[q[adr,m]for m in range(3)],True)
        k=roles[t]
        def obs(j):
            if k==0:return s^(v>>(9+3*j)&7<2-weak)
            if k==1:return b^(v>>(15+4*j)&15>=11)
            return (v>>7&1)^(v>>(23+2*j)&3==0)
        msg=(2*obs(0)+obs(1))^codes[t]
        h=q[adr,t]
        pred=predict(h,msg&2,tie)^(codes[t]&1)
        h.append(msg)
        yield 8*t+2*msg+pred

if __name__=='__main__':
    total=0
    for name,y in [('first',two(True)),('pairs',two(False)),('option',optional()),
                   ('match',triples(False)),('active',triples(True)),('consensus',consensus())]:
        if name in ('match','active','consensus'):
            rows=read(name+'_tape')
            assert all(int(r['start'])==128*i+int(name!='consensus') and len(r['packed'])==128 for i,r in enumerate(rows))
            ref=[ord(c)-65 for r in rows for c in r['packed']]
        else:ref=[tuple(map(int,r.values()))for r in read(name+'_history')]
        pred=list(y)
        assert len(ref)==len(pred)
        for i,(a,b)in enumerate(zip(ref,pred)):assert a==b,(name,i,a,b)
        total+=len(ref)
        print(name,len(ref),'episodes match, start 0')
    print(total,'complete steps replayed in Python')
