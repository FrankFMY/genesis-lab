"""Self-contained small certificate. Run from any directory, Python 3.10+."""
from itertools import product
from math import comb
from fractions import Fraction as Q
from functools import lru_cache

def brute():
    ans=[]
    for mask in product([0,1],repeat=6):
        # Classify using actual interventions on both first relative replies.
        emitted=[tuple(s for s in [0,1] if mask[2*i+s]==s) for i in range(3)]
        for g in product(range(3),repeat=6):
            expected=[(0,),(1,),(0,1)]
            visited=set()
            todo=[(0,0)]
            while todo:
                j,u=todo.pop()
                if emitted[j]!=expected[u]:break
                if (j,u) in visited:continue
                visited.add((j,u))
                for t in (0,1):
                    todo.append((g[2*j+t],t if u==2 or u==t else 2))
            else:ans.append(''.join(map(str,mask+g)))
    assert sorted(ans)==['000111010212','001101022101']
    print('All 46,656 labelled tables. Passing codes:',ans)

def edges(x,y,z,a,b,c):
    return a**(x+z)*b**(y+z)*c**(x+y)

@lru_cache(None)
def rooted(a,b,c):
    z=edges(a,b,c,a,b,c)
    for i,j,k in product(range(1,a+1),range(1,b+1),range(1,c+1)):
        if (i,j,k)==(a,b,c):continue
        ways=comb(a-1,i-1)*comb(b,j)*comb(c,k)
        z-=ways*rooted(i,j,k)*edges(a-i,b-j,c-k,a,b,c)
    assert z>=0
    return z

@lru_cache(None)
def connected(n):
    return sum(comb(n-1,a-1)*comb(n-a,b)*rooted(a,b,n-a-b)
               for a in range(1,n-1) for b in range(1,n-a))

def total(n):
    return sum(comb(n-1,m-1)*connected(m)*(4*n*n)**(n-m) for m in range(3,n+1))

def sources():
    pi=[7,1,1,1,1,1,1,7]
    pairs=[]
    for one in [1,4,7]:
        probs=[1,one,one,7,1,8-one,8-one,7]
        nextpi=[0]*8
        joint=[0]*8
        for abc in range(8):
            for t in (0,1):
                mass=pi[abc]*(probs[abc] if t else 8-probs[abc])
                nextpi[(2*abc+t)%8]+=mass
                joint[2*(abc%4)+t]+=mass
        assert nextpi==[8*i for i in pi]
        pairs.append(joint)
        for t in (0,1):
            # For either value of B and either memory sign, the query is
            # independent of B after averaging over H.
            for w in range(-128,129):
                n=0
                for h in (0,1):
                    s=t^(1-h)
                    v=w+(2*s-1)*32
                    m=int(v>0) if v else s
                    n+=m==s
                assert n==1+int(abs(w)<=32)
    assert pairs[0]==pairs[1]==pairs[2]
    print('Three invariant laws and all 257 trace strengths verified.')

def suffix():
    def after(word):
        s=0
        for b in map(int,word):s=b if s in (2,b) else 2
        return s
    for m in range(1,501):
        x=('01'*m)[:m]
        assert after('00'+x)!=after('11'+x)
    print('Same suffix, different decisions for lengths 1 to 500.')

def boundary():
    for i,j in product(range(17),repeat=2):
        h,e=Q(i,32),Q(j,32)
        k,z=1-2*h,1-2*e
        d=(4-3*k-k*z*z)/(20-15*k+3*k*z*z)
        w=k*z*(1+3*d)/(4-3*k)
        assert 4*d==1-d-z*w
        p=(1+d)/2
        alt=(1-d)*(1-k*p*z*z/(1-k*(1-p)))/4
        assert alt-d==(1-5*d)*(d*d+(1+h)*d-h)/((1+3*d)*(2-k+k*d))
    print('Equal-budget identity on a 17 x 17 rational grid.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    brute()
    assert [total(n) for n in range(1,5)]==[0,0,2,438]
    print('Recursive count through size 8:',[total(n) for n in range(1,9)])
    sources();suffix();boundary()
