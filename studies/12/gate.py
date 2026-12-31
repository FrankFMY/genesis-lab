from model import *
def selected_gate():
    return next(w for w in load('G_witness.json') if w['r']['f']==42626 and w['r']['g']==58499)
def main():
    w=selected_gate();r=w['r'];f,g=r['f'],r['g']
    @lru_cache(None)
    def step(v):return go(v,f,g)
    base=tuple(w['normal'][0]);target=shape(base)
    assert step(history(base,step,19)[-1])==base
    def track(x):
        # ideal trajectory, assuming the common visible pattern remains unchanged
        def clamp(v):
            s,z=step(v);return ((s&~31)|target,z)
        path,cyc,_=orbit(x,clamp,100000)
        assert cyc
        opts=[]
        for y in path+cyc:
            z0=go(y,f,g,zrep=0)[0];z1=go(y,f,g,zrep=65535)[0]
            nz=(z0^target)&31;no=(z1^target)&31
            opts.append((nz,no))
        return len(path),len(cyc),opts
    def get(o,k):
        a,b,v=o
        return v[k if k<a else a+(k-a)%b]
    def first(x):
        seen=set();i=0
        while x not in seen:
            if shape(x)!=target:return i
            seen.add(x);x=step(x);i+=1
        return 0
    def coverage(edges,T):
        # subset test. Each edge represents disjoint allowed bits at some time < T.
        good=[]
        masks=[0]*10
        for i,j,t in edges:
            if T and t>=T:continue
            masks[i]|=1<<j
        for U in range(1024):
            if all(not (U>>i&1 and U&masks[i]) for i in range(10)):good.append(U)
        return max(good,key=int.bit_count),max(u.bit_count() for u in good if u&1)
    summary=[];samples=[];cost=[]
    for phase,x in enumerate(history(base,step,19)):
        start=[x]+[perturb(x,1<<i) for i in range(6,15)]
        tr=[track(y) for y in start];death=[first(y) for y in start]
        L=max(a+b for a,b,v in tr)
        edges=[]
        for i,j in combinations(range(10),2):
            u,v=tr[i],tr[j];m=max(u[0],v[0])+math.lcm(u[1],v[1])
            for t in range(m):
                a,b=get(u,t);c,d=get(v,t)
                if (a&d)|(b&c):
                    edges.append((i,j,t));break
        assert all(not a&b for u in tr for a,b in u[2])
        for horizon in [1,2,4,8,15,32,64,0]:
            best,with0=coverage(edges,horizon)
            summary.append(dict(phase=phase,horizon=horizon,actual=sum(t==0 or (horizon>0 and t>horizon) for t in death),best=best.bit_count(),mask=best,keep_nominal=with0))
        if not phase:
            samples=dict(first=death,edges=edges,histories=[history(y,step,32) for y in start],options=tr)
            assert not any(death)
            assert all((a|b)&16 for u in tr for a,b in u[2])
            for i,y in enumerate(start):
                ref=history(base,step,128);v=y;loss=0
                for t in range(128):
                    z=(v[1]&~31)|(ref[t][1]&31)
                    new=step(v)
                    alt=step((v[0],z))
                    v=(new[0],(new[1]&31)|(alt[1]&~31))
                    if shape(v)!=target:loss=t+1;break
                cost.append(dict(phase=phase,j=i,cut_outgoing_loss=loss))
    write('coverage.csv',summary);save('gate.json',samples);write('outgoing.csv',cost)
    print(summary[:8])
    print('phases infinity',Counter((s['actual'],s['best']) for s in summary if not s['horizon']))
    print('cut outward loss',sum(bool(r['cut_outgoing_loss']) for r in cost))
if __name__=='__main__':main()
