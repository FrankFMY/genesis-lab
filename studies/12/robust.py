"""L. Certificates for the period-five family. Count basins by forward or inverse reachability."""
from model import *
def robust(k,rule=direct):
    n=k*5;s=int('10001'*k,2);z=int('01010'*k,2)
    a=s,z
    def st(x):return rule(x,5462,22643,n)
    assert st(a)==a
    targets=[[4,3,2,3,4],([5,5,2,5,5] if k==1 else [6,7,2,7,6])]
    cases=[]
    for layer0 in range(2):
        for j in range(5):
            x=(s^(1<<j),z) if not layer0 else (s,z^(1<<j))
            track=history(x,st,7)
            assert track.index(a)==targets[layer0][j]
            cases.append(dict(k=k,channel='SZ'[layer0],site=j,returned=track.index(a),delta=' '.join(str((u^s)|((v^z)<<n)) for u,v in track)))
    return cases
def basin(k,alt=False):
    import numpy as np
    n=k*5;m=(1<<n)-1
    grid=np.arange(1<<(2*n),dtype=np.int32)
    a,b=grid&m,grid>>n
    neighbors=lambda x:((x<<1&m)|(x>>(n-1)),(x>>1)|((x&1)<<(n-1)))
    def layer_1(x,y,f):
        l,r=neighbors(x);out=np.zeros_like(x)
        for t in range(16):
            if f>>t&1:out|=(l if t&8 else ~l)&(x if t&4 else ~x)&(r if t&2 else ~r)&(y if t&1 else ~y)
        return out&m
    def layer_2(x,y,f):
        out=np.zeros_like(x)
        for j in range(n):
            key=sum(((x>>((j+h)%n))&1)<<(2-h) for h in (-1,0,1))+((y>>j)&1)
            out|=((f>>key)&1)<<j
        return out
    fn=layer_2 if alt else layer_1
    next_=fn(a,b,5462)|(fn(b,a,22643)<<n)
    for i in range(0,len(grid),109):
        u,v=direct((int(i&m),int(i>>n)),5462,22643,n)
        assert next_[i]==u+(v<<n)
    s=int('10001'*k,2);z=int('01010'*k,2)
    rest=np.array([rot(s,i,n)|(rot(z,i,n)<<n) for i in range(5)])
    assert np.all(next_[rest]==rest)
    isrest=np.zeros_like(grid,dtype=bool);isrest[rest]=1
    if alt:
        final=next_
        for _ in range(2*n):final=final[final]
        good=isrest[final];tot=int(good.sum())
        assert all((final==u).sum()*5==tot for u in rest)
    else:
        good=isrest
        while True:
            new=good[next_]
            if np.array_equal(new,good):break
            good=new
        tot=int(good.sum())
    absent=np.array([all((rot(u,-i,n)&31)!=17 for i in range(n)) for u in range(1<<n)])[a]
    return dict(n=n,starts=len(a),settled=tot,one_phase=tot//5,absent=int(absent.sum()),absent_settled=int((good&absent).sum()),absent_blank=int((absent&(b==0)).sum()),blank_settled=int((good&absent&(b==0)).sum()))
def memory():
    # Confirm the limit on the D witnesses by explicit orbits.
    hist=Counter()
    for r in read('agency.csv'):
        @lru_cache(None)
        def step(x):return direct(x,r['f'],r['g'],6)
        c=0
        for key in 'ab':
            x=r['s'+key],r['z'+key]
            for j in range(6):
                path,cyc,_=orbit((x[0],x[1]^(1<<j)),step,4097);assert cyc
                c+=int(cyc==[x])
        assert r['hidden_robust']==c
        hist[c]+=1
    assert max(hist)==10
    return hist
if __name__=='__main__':
    import sys
    alt='--alt' in sys.argv
    write('radius.csv',[r for k in (1,2,3,4,5,20,100)for r in robust(k,go if alt else direct)])
    data=[basin(k,alt)for k in [1,2]]
    print(data,flush=True);write('basins.csv',data)
    print(memory())
