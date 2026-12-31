"""Independent stationary calculation on FIFO equality patterns using integer elimination."""
from itertools import product
from common import F, M, collision, save


def canon(xs):
    rename = {}
    return tuple(rename.setdefault(x,len(rename)) for x in xs)


def solve(a):
    # Augmented integer matrix. Bareiss elimination, then rational back substitution.
    n=len(a)
    old=1
    for j in range(n-1):
        p=next(i for i in range(j,n) if a[i][j])
        a[j],a[p]=a[p],a[j]
        row=a[j]
        for i in range(j+1,n):
            u=a[i]
            w=u[j]
            for k in range(j+1,n+1):
                u[k],rem=divmod(row[j]*u[k]-w*row[k],old)
                assert rem==0
            u[j]=0
        old=row[j]
    x=[F(0)]*n
    for i in reversed(range(n)):
        x[i]=(F(a[i][-1])-sum(k*v for k,v in zip(a[i][i+1:n],x[i+1:])))/a[i][i]
    return x


def stationary(m,d1,d2):
    def states(d):
        return sorted(set(canon(x) for x in product(range(d),repeat=m)))
    pairs=list(product(states(d1),states(d2)))
    idx={v:i for i,v in enumerate(pairs)}
    n=len(idx)
    scale=8*m*m
    den=scale*d1*d2
    matrix=[[0]*n for _ in pairs]
    prob=[]
    for i,(a,b) in enumerate(pairs):
        q=scale//2+collision(a)-collision(b)
        prob.append(F(q,scale))
        for j in range(d1):
            matrix[idx[canon(a[1:]+(j,)),b]][i]+=q*d2
        for j in range(d2):
            matrix[idx[a,canon(b[1:]+(j,))]][i]+=(scale-q)*d1
        matrix[i][i]-=den
    lhs=[r+[0] for r in matrix[:-1]]+[[1]*(n+1)]
    law=solve(lhs)
    assert min(law)>0 and sum(law)==1
    assert all(sum(x*y for x,y in zip(row,law) if x)==0 for row in matrix)
    rows=[]
    for (a,b),p,w in zip(pairs,prob,law):
        rows.append(dict(state_A=''.join(map(str,a)),state_B=''.join(map(str,b)),weight=w,choose_A=p))
    return sum(p*w for p,w in zip(prob,law)),rows


def bound(m):
    # Center off the occurrence paired with itself. Row events sample the bank
    # at its own visit times without assuming it is iid at an arbitrary clock time.
    c=F(m-1,8*m)
    hi=F(1,2)+c
    lo=F(1,2)-c
    a,b=F(1,2),F(1,4)
    lower=(F(1,2)-c*b/lo)/(1-c*(a/hi+b/lo))
    upper=(F(1,2)-c*b/hi)/(1-c*(a/lo+b/hi))
    return lower,upper


if __name__=='__main__':
    data=[]
    for m in [1,2,3,4,5,8,16,32,64,128,256,1024]:
        lower,upper=bound(m)
        assert lower>F(1,2) or m==1
        exact=''
        if m<=M:
            exact,states=stationary(m,2,4)
            assert lower<=exact<=upper
            print(m,len(states),float(exact),float(lower),float(upper))
            if m==M:save("stationary_states",states)
        data.append(dict(memory=m,lower=lower,upper=upper,exact=exact))
    save('stationary',data)
