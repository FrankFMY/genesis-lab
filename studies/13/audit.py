from model import *
def events():
    return [dict(stream=k,**r)for k in range(2) for r in read('A%d.csv'%k)]
def trycase(r,rule=direct):
    n,f,g,s0,z0,s,z,i,d,j,t=[int(r[k])for k in 'n f g s0 z0 s z i d j t'.split()]
    T=(s,z)
    @lru_cache(None)
    def step(v):return rule(v,f,g,n)
    def dist(v):return (v[0]^s).bit_count()+(v[1]^z).bit_count()
    start=history((s0,z0),step,16)
    assert start[16]==T==step(T) and s0!=s and z0!=z and len({i,j,d})==3
    trials=[];cost=0;beyond=0;bad=0;seq=[];routes=[]
    for h in range(4):
        v=s^((h>>1)<<i),z^((h&1)<<d)
        a=history(v,step,16)
        assert a[-1]==T
        x=a[t];cmd=(x[1]>>j)&1;seq.append(cmd);routes.append(x)
        alt=rule(x,f,g,n,zrep=x[1]^(1<<j))
        assert alt==(a[t+1][0]^1<<j,a[t+1][1])
        u,cy,_=orbit(alt,step,4**n+1)
        assert cy and (cy!=[T] or len(u)+t+1>16)
        cost|=(dist(a[t+1])>dist(alt))<<h
        beyond|=(dist(a[t+1])>dist(a[t]))<<h
        bad|=(cy!=[T])<<h
        trials.append(dict(h=h,start=v,act=cmd,time=a.index(T),free=a,alt=a[:t+1]+history(alt,step,15-t),tail=len(u),cycle=cy,pre=dist(x),now=dist(a[t+1]),other=dist(alt)))
    assert cost==r['cost'] and seq in [[0,1,1,0],[1,0,0,1]] and len(set(routes))==4
    return dict(**r,permanent=bad,worse=beyond,dual=int(cost&6==6),longest=max(v['time']for v in trials),fixed_loss=sum(len(v['cycle'])==1 for v in trials),copy=int(s==z or (s^z)==(1<<n)-1)),dict(case=r,start=start,trials=trials)
def unique(rows):return len({(r['stream'],r['batch'],r['trial'])for r in rows})
if __name__=='__main__':
    a=[];b=[]
    for r in events():
        x,y=trycase(r);a.append(x);b.append(y)
    write('audit.csv',a);save('histories.json',b)
    for k in (0,1,2):
        u=[r for r in a if r['stream']==k or k==2]
        print(k,'sites, worlds, laws')
        for c in [lambda r:True,lambda r:r['permanent']==15,lambda r:r['permanent']==15 and r['cost'],lambda r:r['permanent']==15 and r['dual'],lambda r:r['permanent']==15 and r['dual']and r['worse']&6==6,lambda r:r['permanent']==15 and r['cost'] and not r['copy']]:
            rows=[r for r in u if c(r)]
            print(len(rows),unique(rows),len({(r['f'],r['g'])for r in rows}))
    print(sorted([r for r in a if r['permanent']==15 and r['cost']],key=lambda r:(-int(r['dual'] and r['worse']&6==6),-r['dual'],r['copy'],-r['fixed_loss'],r['longest'],r['t']))[:3])
