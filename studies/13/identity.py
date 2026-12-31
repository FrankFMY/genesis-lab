from audit import *
def distances(x,T,n,rotations=False):
    return min((x[0]^rot(T[0],j,n)).bit_count()+(x[1]^rot(T[1],j,n)).bit_count() for j in range(n if rotations else 1))
def example():
    return dict(n=3,s0=3,z0=0,f=44629,g=5210,s=2,z=1,i=0,d=1,j=2,t=2,cost=6)
def classify(r,y):
    T=r['s'],r['z'];n=r['n'];flip=0;price=0;growth=0
    use=lambda x:distances(x,T,n,True)
    for k,b in enumerate(y['trials']):
        flip|=(int(all(use(z)>0 for z in b['cycle']))<<k)
        t=r['t']
        price|=int(use(b['free'][t+1])>use(b['alt'][t+1]))<<k
        growth|=int(use(b['free'][t+1])>use(b['free'][t]))<<k
    return dict(**r,orbitloss=flip,orbitprice=price,orbitgrowth=growth)
def survey(r):
    n,f,g,s,z,j=[r[k]for k in 'n f g s z j'.split()];T=s,z
    @lru_cache(None)
    def step(v):return direct(v,f,g,n)
    rows=[]
    for a,b in product(range(1<<n),repeat=2):
        x=a,b
        p=step(x);y=direct(x,f,g,n,zrep=b^(1<<j))
        def assess(w):
            pre,c,_=orbit(w,step,4**n+1)
            assert c
            return int(c==[T]),int(any(distances(u,T,n,True)==0 for u in c))
        w=assess(p);v=assess(y)
        rows.append(dict(s=a,z=b,errors=distances(x,T,n),signal=(b>>j)&1,free=w[0],other=v[0],free_orbit=w[1],other_orbit=v[1],after=distances(p,T,n),alt=distances(y,T,n)))
    return rows
if __name__=='__main__':
    a=[classify(r,y)for r,y in zip(read('audit.csv'),load('histories.json'))]
    write('identity.csv',a);u=[r for r in a if r['orbitloss']==15]
    for v in (u,[r for r in u if r['orbitprice']],[r for r in u if r['orbitprice']&r['orbitgrowth']&6==6]):
        print(len(v),unique(v))
        if v:print(v[0])
    x,y=trycase(example());print('short',classify(x,y));save('short.json',y)
    a=survey(example());write('all64.csv',a)
    for d in range(7):
        print(d,Counter((r['free'],r['other'])for r in a if r['errors']==d))
    print(Counter((r['free'],r['other'])for r in a))
    for k in (3,4):
        data=[]
        for r in read('small%d.csv'%k):
            if r['worse']&r['cost']&6!=6:continue
            u=r.copy();del u['worse'];s=u['s'];z=u['z'];target=(s,z)
            st=lru_cache(None)(lambda v:go(v,u['f'],u['g'],k))
            starts=[]
            for a0,b0 in product(range(1<<k),repeat=2):
                if a0!=s and b0!=z and history((a0,b0),st,16)[-1]==target:starts.append((a0,b0))
            if not starts:continue
            u.update(n=k,s0=starts[0][0],z0=starts[0][1])
            v,y=trycase(u);out=classify(v,y);data.append(dict(**out,starts=len(starts)))
        write('strong%d.csv'%k,data)
        print(k,len(data),sum(r['orbitloss']==15 for r in data),sum(r['orbitloss']==15 and r['orbitprice']&r['orbitgrowth']&6==6 for r in data))
