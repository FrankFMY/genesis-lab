"""Portable witnesses for Genesis 13. Only the Python 3 standard library is needed.
All states written as (visible, memory). Codes and table indexing are independent of data files.
"""
from itertools import product
from fractions import Fraction
from collections import Counter
import math
P=((2,2,2,2),(2,2,2,2),(2,1,0,2),(2,0,1,2),(1,1,1,2))
M=((3,2,0,3,4),(2,1,3,4,2),(2,1,4,2,4),(3,4,0,4,3),(4,1,0,2,3))
def tick(x,m=0,force=None,p=P,w=M):
    q,h=x
    act=p[h][q] if force is None else force
    effect=((0,1,2),(0,2,1))[m][act]
    index=((0,0,0),(0,1,2),(0,3,4))[act][effect]
    return (q^effect,w[h][index])
def path(x,fn,n):
    p=[x]
    for _ in range(n):p.append(fn(p[-1]))
    return p
def solitary():
    for m in (0,1):
        for q in (0,3):
            y=(2,2) if ((q==0)^bool(m)) else (1,3)
            assert path((q,4),lambda x:tick(x,m),8)[-1]==y
            for z in range(4):assert path((z,y[1]),lambda x:tick(x,m),8)[-1]==y
    assert path((0,3),tick,3)==[(0,3),(2,3),(3,4),(1,3)]
    y=tick((0,3),force=1)
    assert path(y,tick,2)==[(1,4),(0,1),(2,2)]
    assert tick((2,2))==(2,2)
    assert (y[0],tick((0,3))[1])==(1,3)
    print('Single machine. Both attractors, all restoration probes, and the detour checked.')
def turn(v,who):
    q,h,k=v
    if who=='A':
        z,t=tick((q,h))
        return z,t,k
    if who=='B':
        z,t=tick((3^q,k),1)
        return 3^z,h,t
    a=turn(v,'A');b=turn(v,'B')
    return q^a[0]^b[0],a[1],b[2]
def block(v,code):
    for who in code:v=turn(v,who)
    return v
def pair():
    start=(3,4,4);goal=(2,2,3)
    assert turn(start,'A')==(1,3,4)
    for code,tail,period in [('AB',6,1),('BA',11,1),('AABB',1,1),('S',1,3)]:
        traj=path(start,lambda x:block(x,code),tail+period)
        assert len(set(traj))==len(traj)-1 and traj[tail]==traj[-1]
        assert (traj[-1]==goal)==(code in ('AB','BA'))
    # Equal-frequency counterexample. There is a checkpoint every 8 turns.
    x=block(start,'A'*8)
    assert x==(1,3,4)
    for _ in range(2):
        x=block(x,'B'*8)
        assert x==(2,3,3)
        x=block(x,'A'*8)
        assert x==(1,3,3)
    for d in (1,2,3):
        for order in ['AB','BA']:
            assert path((2^d,2,3),lambda x:block(x,order),12)[-1]==goal
    # Build the finite asynchronous transition graph.
    v=[start];a={}
    for x in v:
        a[x]=[turn(x,j) for j in ('A','B')]
        for y in a[x]:
            if y not in v:v.append(y)
    assert len(v)==46 and a[goal]==[goal,goal]
    back={goal}
    for _ in range(8):back=back|{x for x in v if set(a[x])&back}
    assert back==set(v)
    # Bellman equations using integer coefficients, then rational substitution.
    v.remove(goal);N=len(v)
    A=[[2*int(i==j)-a[x].count(y) for j,y in enumerate(v)]+[2] for i,x in enumerate(v)]
    for k in range(N):
        assert A[k][k]!=0
        for j in range(k+1,N):
            if A[j][k]:
                row=[A[k][k]*u-A[j][k]*w for u,w in zip(A[j],A[k])]
                d=math.gcd(*row);A[j]=[t//d for t in row]
    sol=[Fraction(0)]*N
    for i in reversed(range(N)):sol[i]=(Fraction(A[i][-1])-sum(u*t for u,t in zip(A[i][:-1],sol)))/A[i][i]
    assert sol[0]==Fraction(11951,270)
    print('Joint system. 46 states, one absorbing state, expected single turns',sol[0])
def ring():
    def bit(x,i):return (x>>(i%4))%2
    def layer(x,y,rule):
        values=[]
        for i in range(4):
            q=8*bit(x,i-1)+4*bit(x,i)+2*bit(x,i+1)+bit(y,i)
            values.append(rule>>q&1)
        return sum(k<<i for i,k in enumerate(values))
    def step(v,change=False):
        a,b=v
        return layer(a,b^(4 if change else 0),38642),layer(b,a,19770)
    home=(3,1)
    assert path((0,3),step,7)[-1]==home==step(home)
    def shift(a):return a>>1|((a&1)*8)
    copies=[home]
    for _ in range(3):copies.append(tuple(map(shift,copies[-1])))
    def dist(v,y):return sum((a^b).bit_count() for a,b in zip(v,y))
    def cost(v):return min(dist(v,w)for w in copies)
    for h in range(4):
        x=(3^(h&2),1^(h&1));v=path(x,step,16)
        assert v.index(home)==[0,10,8,9][h]
        assert bit(v[2][1],2)==int(h in (1,2))
        u=step(v[2],True)
        assert not any(y in copies for y in path(u,step,256))
        if h in (1,2):
            for d in (cost,lambda x:dist(x,home)):
                assert d(v[3])>max(d(u),d(v[2]))
    print('Four-site ring. All histories and the price under both identity conventions checked.')
def rewrite():
    p=((1,0,1,2),(1,1,0,2),(2,2,0,1),(2,0,2,1),(2,2,2,1))
    w=((0,0,1,3,1),(1,0,1,0,2),(2,3,1,3,2),(3,0,2,3,2),(4,2,3,1,0))
    def step(x):return tick(x,p=p,w=w)
    for g,b in product([1,2],repeat=2):
        a=(g,2*g-2)
        assert step(a)==a
        u=step((g^b,a[1]))
        assert path(u,step,8)[-1]==a
        z=step((u[0]^b,u[1]))
        assert z[0]==g
        for q in range(4):assert path((q,z[1]),step,8)[-1]==(b,2*b-2)
        for gap in (2,3,4):
            y=path(u,step,gap-1)[-1]
            assert path((y[0]^b,y[1]),step,8)[-1]==a
    print('Two consecutive interventions set a switchable reference. Single or spaced interventions do not.')
if __name__=='__main__':
    assert __debug__
    ring();solitary();rewrite();pair()
