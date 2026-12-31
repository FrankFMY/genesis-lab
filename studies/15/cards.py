"""Named row queries on otherwise anonymous cycle channels."""
from common import *
def split(n,h=1):
    if n==0:yield ()
    for i in range(h,n+1):
        for p in split(n-i,i):yield (i,)+p
def sym(p):return prod(factorial(i) for i in Counter(p).values())
@lru_cache(None)
def one(n,k):
    if k==0:return {():1}
    if k==n:return {(-n,):1}
    out={}
    for p in split(k):
        r=len(p)
        if r<=n-k:out[p]=n*comb(n-k-1,r-1)*factorial(r-1)//sym(p)
    assert sum(out.values())==comb(n,k)
    return out
def two(m,k):
    z=Counter()
    for i in range(max(k-m,0),min(m,k)+1):
        for a,x in one(m,i).items():
            for b,y in one(m,k-i).items():z[tuple(sorted(a+b))]+=x*y
    assert sum(z.values())==comb(2*m,k)
    return z
def direct(lens):
    # Read actual button-to-output sets. Reconstruct the overlap graph independently.
    base=0;rows=[]
    for n in lens:
        rows.extend([{base+i,base+(i+1)%n}for i in range(n)]);base+=n
    neighbors=[[j for j,y in enumerate(rows) if j!=i and x&y]for i,x in enumerate(rows)]
    dist=[Counter()for _ in range(base+1)]
    for k in range(base+1):
        for subset in combinations(range(base),k):
            avail=set(subset);parts=[]
            while avail:
                x=avail.pop();q=[x];edges=0
                for a in q:
                    for b in neighbors[a]:
                        edges+=int(b in subset)
                        if b in avail:avail.remove(b);q.append(b)
                parts.append(-len(q)if edges==2*len(q)else len(q))
            dist[k][tuple(sorted(parts))]+=1
    return dist
def main():
    rows=[];critical=[];summary=[]
    for m in range(3,18,2):
        N=2*m
        if m<=9:d1,d2=direct((N,)),direct((m,m))
        perfect=None;prev=0
        for k in range(N+1):
            a=one(N,k);b=two(m,k)
            if m<=9:assert d1[k]==a and d2[k]==b
            assert k>=m or a==b
            l1=sum(abs(a.get(p,0)-b.get(p,0))for p in a.keys()|b.keys())
            tv=Fraction(l1,2*comb(N,k));success=(1+tv)/2
            assert success>=prev
            if success==1 and perfect is None:perfect=k
            prev=success
            rows.append(dict(m=m,k=k,one=len(a),two=len(b),ways=comb(N,k),L1=l1,tv=tv,success=success))
            if k==m:
                assert l1==2**(m+1)
                for p in sorted(a.keys()|b.keys()):
                    diff=b.get(p,0)-a.get(p,0)
                    assert diff==(2 if p==(-m,)else (-1)**len(p)*2*m*factorial(len(p)-1)//sym(p))
                    critical.append(dict(m=m,parts=' '.join(map(str,p)),one=a.get(p,0),two=b.get(p,0),delta=diff))
        summary.append(dict(m=m,cap='log2('+str(m)+')',Mone=m,Mtwo=m-1,blind=m-1,first=(1+Fraction(2**m,comb(N,m)))/2,perfect=perfect))
    write('queries',rows);write('critical',critical);write('info',summary);print(summary)
if __name__=='__main__':main()
