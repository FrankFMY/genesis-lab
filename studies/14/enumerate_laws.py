"""Exact factorization of the labelled permutation family."""
from basics import *
def strict(t):
    return all(t[i][j] for i,j in EDGES) and all(t[i][k]==1 for i,j,k in permutations(I,3)if t[i][j]==t[j][k]==1)
def level(p,q,start,k):
    pool={start}
    for _ in range(k):pool={f[x] for f in (p,q) for x in pool}
    return pool
def diam(p,q):
    # Reaching all 20 points from a single ordered pair is enough for permutations.
    pool={(0,1)}
    while True:
        new=pool|{(u[i],u[j]) for i,j in pool for u in (p,q)}
        if new==pool:break
        pool=new
    return len(pool)
def key(r,s):
    u,v,p,q=local(r,s)
    widths=[len(level(p,q,x,6))for x in I]
    return dict(r=signature(r),s=signature(s),u=signature(u),v=signature(v),p=signature(p),q=signature(q),quiet=int(power(r,12)==I),reach=min(widths),pairs=diam(p,q),swaps=sum(u[i]==j and u[j]==i for i,j in EDGES))
def main():
    cc=Counter();orders={}
    for code in product([-1,0,1],repeat=10):
        t=signs(code);a=0 not in code;b=strict(t)
        cc['all']+=1;cc['decisive']+=a;cc['strict']+=b
        if b:
            k=tuple(sorted(I,key=lambda i:t[i].count(1)))
            assert k not in orders
            orders[k]=t
    assert len(orders)==120
    rows=[key(r,s)for r,s in product(PERMS,repeat=2)]
    write('laws',rows)
    summary=dict(comparators=dict(cc),all=len(rows)*cc['all'])
    print(summary)
    for k,fn in [('allDynamics',lambda r:True),('quiet',lambda r:r['quiet']),('six',lambda r:r['reach']==5),('pairs',lambda r:r['pairs']==20),('swap',lambda r:r['swaps']>0)]:
        rows=[r for r in rows if fn(r)]
        summary[k]=dict(dynamics=len(rows),withStrict=len(rows)*120,endpoints=sum(r['swaps']*12 for r in rows));print(k,summary[k])
    candidates=[]
    for a in rows:
        u=decode(a['u'])
        for key0 in sorted(orders):
            i,j=key0[0],key0[-1]
            if u[i]==j and u[j]==i:candidates.append((a,key0))
    assert len(candidates)==summary['swap']['endpoints']
    dump('family',summary)
    if candidates:
        ix=random.Random(SEEDS[0]).randrange(len(candidates));a,k=candidates[ix]
        d=dict(index=ix,**{v:decode(a[v]) for v in 'rsuvpq'},t=orders[k],order=k)
        print(d);dump('witness',d)
if __name__=='__main__':main()
