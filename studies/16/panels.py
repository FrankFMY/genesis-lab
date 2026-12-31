"""Exploratory noisy transfer. Enumeration uses exact integers and fractions."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from math import gcd
from classify import save


def panels(n):
    # One representative per difference set up to multiplication by a unit.
    seen=set()
    for i,j in combinations(range(1,n),2):
        D={0,i,n-i,j,n-j,j-i,n-j+i}
        if len(D)!=7 or gcd(n,i,j)!=1:
            continue
        key=min(tuple(sorted(x*k%n for x in D)) for k in range(1,n) if gcd(n,k)==1)
        if key not in seen:
            seen.add(key)
            yield (i,j),D


def evaluate(n,D):
    full=(1<<n)-1
    allowed=[full ^ sum(1<<((i+x)%n) for x in D) for i in range(n)]
    @lru_cache(None)
    def poly(s):
        if not s:
            return (1,)
        bit=s&-s
        a=poly(s-bit)
        b=poly(s & allowed[bit.bit_length()-1])
        out=list(a)+(len(b)+1-len(a))*[0]
        for i,k in enumerate(b):
            out[i+1]+=k
        return tuple(out)
    @lru_cache(None)
    def greedy(s):
        if not s:
            return (F(1),)
        v=Counter()
        t=s
        while t:
            bit=t&-t
            t-=bit
            h=greedy(s&allowed[bit.bit_length()-1])
            for i,k in enumerate(h):
                if k:
                    v[i+1]+=k
        return tuple(v[i]/s.bit_count() if v[i] else F(0) for i in range(max(v)+1))
    a=poly(full)
    b=greedy(full)
    assert a[:3]==(1,n,n*(n-7)//2) or (n==7 and a==(1,7))
    assert len(a)==len(b) and sum(b)==1
    poly.cache_clear()
    greedy.cache_clear()
    return a,b


def Z(poly,z):
    return sum(k*z**i for i,k in enumerate(poly))


def compare(a,b):
    # One tap in each chamber. A uniformly sampled lamp fires if it was occupied.
    n=a['n']
    x,y=F(3*a['mean'],n),F(3*b['mean'],n)
    return dict(n=n,A=a['id'],B=b['id'],MA=a['M'],MB=b['M'],
                Aonly=x*(1-y),Bonly=y*(1-x),tie=x*y+(1-x)*(1-y),
                tap=(1+x-y)/2,
                residence1=F(a['Z1'],a['Z1']+b['Z1']),
                residence2=F(a['Z2'],a['Z2']+b['Z2']))


def main():
    dataset=[]
    pairs=[]
    for n in range(7,32):
        cases=[]
        for (i,j),D in panels(n):
            p,g=evaluate(n,D)
            cases.append(dict(n=n,id=f"0-{i}-{j}",M=len(p)-1,
                counts=' '.join(map(str,p)),law=' '.join(map(str,g)),
                mean=sum(i*k for i,k in enumerate(g)),Z1=Z(p,1),Z2=Z(p,2)))
        dataset.extend(cases)
        for a,b in combinations(cases,2):
            pairs.append(compare(a,b) if a['M']>=b['M'] else compare(b,a))
    save('channels',dataset)
    save('channel_pairs',pairs)
    print("channels",len(dataset),"pairs",len(pairs))
    summary=[]
    for metric in ('tap','residence1','residence2'):
        for label,T in [('unequal',lambda x:x['MA']!=x['MB']),
                        ('same_parity',lambda x:x['MA']>x['MB'] and (x['MA']-x['MB'])%2==0),
                        ('equal',lambda x:x['MA']==x['MB'])]:
            z=Counter((y>F(1,2))-(y<F(1,2)) for y in [p[metric]for p in pairs if T(p)])
            summary.append(dict(metric=metric,subset=label,total=sum(z.values()),above=z[1],below=z[-1],tied=z[0]))
    save('channel_summary',summary)


if __name__=="__main__":
    main()
