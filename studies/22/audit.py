"""Second implementation of complete primary histories and exact readouts."""
from common import read,HERE
import sys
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
from itertools import permutations,product

def perm(g,n):
    x=list(range(n))
    for i in range(n):
        j=g(i+1);x[i],x[j]=x[j],x[i]
    return x
def cov(trace):
    if not trace:return F(0)
    s=F(0)
    for t in range(3):
        q=[(x//4%4,x%4)for x in trace if x//16==t]
        if not q:continue
        row,col=map(Counter,zip(*q))
        n=len(q)
        s+=F(sum(abs(n*q.count((i,j))-row[i]*col[j])for i,j in product(range(4),repeat=2)),2*n)
    return s/len(trace)
def point(g,i):
    a,b,c=i%4,i//4%4,i//16
    return [a,b,c,(a+b+g)%4,(b+c+g//4)%4,(a+c+g//16)%4]
def group(x):
    a,b,c,u,v,w=x
    return (u-a-b)%4+4*((v-b-c)%4)+16*((w-a-c)%4)
def shift(e):
    i,d=e(6),e(3)+1
    while True:
        x=point(e(62)+2,e(64));other=x.copy()
        other[i]=(other[i]+d)%4
        if group(other)>=2:return x,other
def reproduce(which):
    first=which=='timing';echo=which=='echo'
    g=Stream(seeds[0 if first else 25 if echo else 23])
    cfg,e,act=[Stream(g())for _ in range(3)]
    buttons=perm(cfg,3);topics=perm(cfg,3)
    codes=[(perm(cfg,4),perm(cfg,4))for _ in range(3)]
    banks=[[deque(maxlen=64)for i in range(3)]for j in range(2)]
    scores=[[F(0)]*3 for j in range(2)]
    fs=list(permutations(range(4)))
    life=read('history'if first else which+'_history')
    assert len(life)==(16384 if first else 6144)
    for t,row in enumerate(life):
        h=t%2;b=t//(4096 if first else 2048)
        high=(h==int(b==1)) and not (first and b==2)
        if first:
            # Distinct and equal index pairs both included, for replacement sampling.
            def mass(r):
                return 4096-len(r)**2+48*sum(r.count(x)for x in r)
            m=list(map(mass,banks[h]));u=act(sum(m))
            a=0 if u<m[0]else 2 if u>=m[0]+m[1] else 1
        elif act(4)==0:a=act(3)
        else:
            s=scores[h];ties=[i for i in range(3)if s[i]==max(s)]
            a=ties[act(len(ties))]
        k=buttons[a]
        if first:
            v=e();j=[0,0,0,0,1,1,2][e(7)]
            truth=(v>>(2*j))%4;noise=(v>>8)%4
        else:
            laws=[e(144)for _ in range(3)]
            j=[0,0,0,0,1,1,2][e(7)]
            if echo:x,y=shift(e)
            other=point(e(62)+2,e(64))
            if not echo:x=other
            noise,dummy=e(4),e(4)
            if echo:e(144)
            feature,p=divmod(laws[j],24)
            truth=fs[p][x[feature]]
        available=j==k or (j==0 and not high)
        z=truth if available else noise
        v=(fs[p][y[feature]]if available else dummy) if echo else truth
        key=16*topics[j]+4*codes[j][0][z]+codes[j][1][v]
        out=[t,a,key,k]+([]if first else[j,z]+([v]if echo else[])+[truth,int(high),noise])
        assert list(map(int,row.values()))==out,(which,t)
        banks[h][a].append(key)
        if not first:scores[h][a]=cov(banks[h][a])
    print(which,len(life),'consecutive decisions and observations reproduced')

def directional():
    table=read('directional_examples')
    tar=[r for r in read('direction')if r['depth']=='0']
    for world in sorted({r['world']for r in table}):
        rows=[r for r in table if r['world']==world]
        motor={int(r['motor']):int(r['role']) for r in rows}
        # Recover topic names from the independently generated configuration.
        seeds0=Stream(seeds[20]);g=Stream(seeds0())
        assert perm(g,3)==[motor[i]for i in range(3)]
        topics=perm(g,3)
        p=(0,4,3)if world=='obsolete'else(1,2,4)if world in ('restore','no_archive')else(4,2,1)
        value={k:[0]*3 for k in 'DIAF'}
        for j,t in enumerate(topics):
            m=[Counter()for _ in range(3)];obs=[[]for _ in range(3)]
            for r in rows:
                if int(r['topic'])==t:
                    a,z,y,n=map(int,[r[x]for x in ['role','z','y','count']])
                    m[a][z,y]=n;obs[a].extend([z*4+y]*n)
                    value['A'][a]+=p[j]*n*(r['y']==r['link'])
            for a in range(3):
                assert len(obs[a])==16
                value['I'][a]+=p[j]*cov(obs[a])
                value['D'][a]+=p[j]*sum(abs(3*m[a][cell]-sum(u[cell]for u in m)) for cell in m[a])
        for r in tar:
            if r['world']!=world:continue
            v=value[r['readout']]
            assert [int(r[k+'6']) for k in 'PNR']==[3072//v.count(max(v))*(s==max(v)) for s in v]
    print('All exact direction choices independently reconstructed.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    for s in ('timing','rehearsal','echo'):reproduce(s)
    directional()
