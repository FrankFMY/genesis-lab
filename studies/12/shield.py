from model import *
def sources():
    return [dict(a=i,**r) for i in [0,1] for r in read(f'C{i}.csv') if r['sign']==1]
def inspect(r):
    f,g=r['f'],r['g']
    @lru_cache(None)
    def st(x):return go(x,f,g)
    a=history(canon(r),st,32)[-1];T=r['target'];assert shape(a)==T
    tail,cycle,_=orbit(a,st,2048)
    base=history(a,st,15);traces=[base]+[history(perturb(a,1<<j),st,15) for j in range(5,16)]
    def replay(x,signals):
        path=[x]
        for z in signals:
            x=go(x,f,g,zrep=(x[1]&~31)|z);path.append(x)
        return path
    zs=[[z&31 for s,z in y[:-1]] for y in traces]
    M=[[int(all(shape(v)==T for v in replay(y[0],sig))) for sig in zs] for y in traces]
    ztr=[replay(y[0],zs[0]) for y in traces]
    assert all(M[i][i] for i in range(12))
    assert sum(M[i+1][0]<<i for i in range(11))==r['tape']
    const=[]
    for z in range(32):
        const.append(sum(all(shape(v)==T for v in replay(y[0],[z]*15)) for y in traces))
    rec=dict(key=code(r),f=f,g=g,tail=len(tail),cycle=len(cycle),wins=11-sum(M[i][0] for i in range(1,12)),perm=sum(sum(y[1:]) for y in M[1:]),donor_best=max(map(sum,zip(*M))),const_best=max(const))
    return rec,dict(r=r,stats=rec,live=traces,tape=ztr,matrix=M)
if __name__=='__main__':
    a=[];b=[]
    for r in sources():
        z,v=inspect(r);a.append(z);b.append(v)
    write('shield.csv',a);save('shield.json',b)
    assert all(r['const_best']==12 for r in a)
