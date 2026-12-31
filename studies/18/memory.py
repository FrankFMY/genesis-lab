"""State lower bound and recurrence verified against sets of possible worlds."""
from common import F,save
from itertools import product,combinations
from math import comb,factorial,lgamma,log,log10

def histories(n):
    # No status is computed by the random controller. This is the observer's test.
    worlds=list(product((0,1),repeat=n+1))
    records=list(product(range(n),(0,1),(0,1)))
    # Use U as the command on an X=0 episode and direct Y for the response.
    ok={a:sum(1<<j for j,(h,*b) in enumerate(worlds)
              if (b[a[0]]^(a[1] if h else 0))==a[2]) for a in records}
    H1=sum(1<<j for j,w in enumerate(worlds) if w[0])
    def result(w):
        if not w:return -1
        if w&H1==0:return 0
        if w&H1==w:return 1
        return 2
    initial=(1<<len(worlds))-1
    pending=[initial]; visited={initial}; signatures=[]
    e=0; allowed=1; total=0;distrib={}
    while pending:
        w=pending.pop()
        signature=tuple(result(w & ok[a])for a in records)
        signatures.append(signature)
        choices=0
        for c,d in product(range(n),range(2)):
            options={result(w & ok[c,d,r])for r in (0,1)} - {-1}
            if w==initial or 2 not in options:choices+=1
        assert choices>0
        distrib[choices]=distrib.get(choices,0)+1
        allowed*=choices
        for a in records:
            child=w & ok[a]
            if not child: continue
            e+=1
            if result(child)==2 and child not in visited:
                pending.append(child)
                visited.add(child)
    for s,t in combinations(signatures,2):
        assert any(l!=r and min(l,r)>=0 for l,r in zip(s,t))
        total+=1
    assert len(visited)==5**n
    assert e==16*n*5**(n-1)
    assert total==comb(5**n,2)
    assert distrib=={2*n:1,**{j:comb(n,j)*4**j for j in range(1,n+1)}}
    return e,total,allowed

def table(n,raw):
    k=5**n+2; actions=2*n+1; e=16*n*5**(n-1)
    # Cue-conditioned tables have one instruction and transition per cue.
    repeat=2 if raw else 1
    la=log(2*n)+sum(comb(n,j)*4**j*log(j)for j in range(1,n+1))
    ln=lgamma(k)-log(4)+repeat*(la-k*log(actions)-e*log(k))
    p=''
    if n<=2:
        allowed=histories(n)[2]
        p=F(factorial(k-1),4)*F(allowed,actions**k*k**e)**repeat
        assert abs(float(ln)-log(p.numerator)+log(p.denominator))<1e-8
    return dict(colours=n,coordinates='raw'if raw else 'relative',states=k,
                histories=5**n,obligatory_edges=repeat*e,
                log10_probability=f'{ln/log(10):.6f}',exact=p)

def main():
    rows=[]
    for n in range(1,5):
        e,p,q=histories(n)
        rows.append(dict(colours=n,worlds=2**(n+1),unresolved=5**n,states=5**n+2,
                         edges=e,distinguished_pairs=p,free_min=5))
    save('memory',rows)
    save('minimal_tables',[table(n,t)for n in range(1,7)for t in range(2)])
    print('Every unresolved pair distinguished through four colours.')
if __name__=='__main__':main()
