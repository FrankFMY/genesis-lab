"""Secondary screen. Exact gate values 0, 1/2 and 1. Uses integers throughout comparisons."""
import itertools
from collections import defaultdict, Counter
from classify import save,table,distributions

def assess(rows,g):
    # Store twice the emission rate as a rational (numerator, denominator).
    seen = {}
    passing = [0]*8
    for q,d,_,n,x,y in rows:
        L=sum(i*j for i,j in zip(x,g))
        S=sum(i*j for i,j in zip(y,g))
        if d not in seen:
            if d>1:
                a,b=seen[d-1]
                if L*b==a*n: break
                sign=1 if L*b>a*n else -1
                if d==2: direction=sign
                if sign!=direction:break
            seen[d]=(L,n)
        a,b=seen[d]
        z,w=seen[1]
        if a*n!=L*b or S*w!=z*n:break
        if q==d:passing[q-2]=direction
    return passing

def main():
    stats=[]; survivors=[]
    for coupled in (0,1):
        for r in range(256):
            v=groups[r,coupled]
            assert [(q,d) for q,d,*_ in v if q==d]==[(i,i)for i in range(2,10)]
            for g in itertools.product(range(3),repeat=4):
                # The last word at each q is the all-distinct case.
                values=assess(v,g)
                stats.append((coupled,r,g,values))
                if values[-1]:
                    survivors.append(dict(coupled=coupled,rule=r,gate2=''.join(map(str,g)),sign=values[-1]))
    def ok(t,kind):
        if kind=='all':return True
        if kind=='binary':return 1 not in t[2]
        return len(set(table(t[1])))==4
    counts=[]
    for c in (0,1):
        for kind in ('binary','all','reversible'):
            pop=[s for s in stats if s[0]==c and ok(s,kind)]
            for i in range(8):
                bins=Counter(s[-1][i] for s in pop)
                assert bins[1]==bins[-1]
                counts.append(dict(coupled=c,kind=kind,through=2+i,total=len(pop),up=bins[1],down=bins[-1]))
    save('frontier',counts);save('half_gates',survivors)
    for c in (0,1):
        print(c,Counter(x['gate2']for x in survivors if x['coupled']==c and x['sign']==1))

if __name__=="__main__":
    groups=distributions()
    main()
