from model import *
def test(r):
    f,g=r['f'],r['g']
    @lru_cache(None)
    def step(x):return go(x,f,g)
    a=history(canon(r),step,32)[-1];T=shape(a)
    steady=step(a)==a
    @lru_cache(None)
    def tape(x,z):return go(x,f,g,zrep=(x[1]&~31)|z)
    def check(v):return int(all(shape(x)==T for x in v[8:16]))
    def follow(x,t):return history(x,step,t)
    base=follow(a,18);assert all(shape(x)==T for x in base)
    xs=[a]+[perturb(a,1<<j) for j in range(5)]
    def replay(x,signals):
        path=[x]
        for z in signals:
            x=tape(x,z);path.append(x)
        return path
    paths=[follow(x,15) for x in xs];zs=[[z&31 for s,z in y[:-1]] for y in paths]
    M=[[check(replay(x,seq)) for seq in zs] for x in xs]
    assert all(M[i][i] for i in range(6))
    assert sum(M[i+1][0]<<i for i in range(5))==(r['tape']&31)
    C=[[check(replay(x,[k]*15)) for k in range(32)] for x in xs]
    # replay only material inputs to the signal field (sensor cut) or only the action input
    def challenge(x,mode=0):
        v=[x]
        for i in range(15):
            if mode==0:x=step(x)
            elif mode==1:x=tape(x,base[i][1]&31)
            elif mode==2:x=go(x,f,g,srep=(x[0]&~31)|(base[i][0]&31))
            elif mode==3:x=go(x,f,g,zrep=base[i][1])
            v.append(x)
        return check(v)
    def nd(x,tape=False):
        z=(x,0)
        def pair(arg):
            w,idx=arg
            return ((go(w,f,g,zrep=(w[1]&~31)|(idx[1]&31)) if tape else step(w)),step(idx))
        u,v,_=orbit((x,a),pair,2048)
        return -1 if not v else int(all(shape(w[0])==T for w in u[8:]+v))
    def ret(x):
        for i in range(65):
            if x==a:return i
            x=step(x)
        return -1
    R0=[ret(x) for x in xs[1:]]
    full=steady and min(R0)>0
    zxs=[(a[0],a[1]^(1<<j)) for j in range(5)]
    x2=[(a[0]^(1<<i)^(1<<j),a[1]) for i,j in combinations(range(5),2)]
    ext=[(a[0]^(1<<j),a[1]) for j in range(5,16)]
    cf=lambda group,mode:sum(challenge(x,mode) for x in group)
    key=code(r)
    vals=dict(key=key,f=f,g=g,steady=int(steady),full=int(full),maxreturn=max(R0) if full else -1,nominal=sum(M[i][0] for i in range(1,6)),
        perm=sum(sum(z[1:]) for z in M[1:]),donor_best=max(map(sum,zip(*M))),const_best=max(map(sum,zip(*C))),off_best=max(map(sum,zip(*M[1:]))),
        sense=cf(xs[1:],2),all_cut=cf(xs[1:],3),z_shock=cf(zxs,0),double=cf(x2,0),double_tape=cf(x2,1),outside=cf(ext,0),outside_tape=cf(ext,1),forever=0,tape_forever=0)
    for k in [0,1]:
        a0=[nd(x,k) for x in xs[1:]]
        vals['tape_forever' if k else 'forever']=sum(a0) if min(a0)>=0 else -1
    return vals,dict(key=key,inputs=r,x=a,R0=R0,M=M,C=C,paths=paths)
if __name__=='__main__':
    a=[];b=[]
    for r in source():
        v,s=test(r);a.append(v);b.append(s)
    write('challenges.csv',a);save('matrices.json',b)
    for c in ('steady','full','forever','tape_forever','perm','donor_best','const_best','sense','z_shock'):print(c,Counter(r[c] for r in a))
    for r in a:
        if r['full'] and r['donor_best']<6 and r['const_best']<6:print(r['key'],r['f'],r['nominal'],r['perm'],r['sense'],r['tape_forever'])
