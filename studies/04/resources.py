"""Stress one non-refillable sample and corrupted lab notes."""
from followup import *
from bounds import *
def decode(log,erased=None):
    state=Version();x=int("".join(map(str,WARM[-6:])),2)
    for t,(a,y,z,_,_) in enumerate(log,1):
        x=(x*2+a)&63
        if t==erased:
            assert t>32
            if z!=None:state.ref(t,x,z)
        else:state.step(t,x,y,z)
    return state.current(len(log))
def marks():
    data=[['family','i','world_seed','damage','strategy','left','correct','wrong','rejected']]
    for f,i,s,b in samples(150,3):
        w=world(f,s)
        log=replay(w,'cycle_event',b,224,2)
        assert decode(log)==log[-1][3]==1<<w[-1]
        mismatches=[t for t,(_,y,_,_,_) in enumerate(log,1) if t>=33 and y]
        for kind in ['uniform','positive']:
            rng=random.Random(s+177)
            t=rng.choice(mismatches if kind=='positive' and mismatches else range(33,225))
            a,y,z,S,n=log[t-1]
            broken=log[:]
            broken[t-1]=a,y^1,z,S,n
            for name,M in [('one',decode(broken)),('erase',decode(broken,t)),('vote',decode(log))]:
                # For three stored copies with exactly one corrupted copy, vote is identically original.
                data.append([f,i,s,kind,name,M.bit_count(),int(M==1<<w[-1]),int(M.bit_count()==1 and M!=1<<w[-1]),int(not M)])
    save('notes',data)
    for k,j in itertools.product(['uniform','positive'],['one','erase','vote']):
        sub=[x for x in data[1:] if x[3:5]==[k,j]]
        print(k,j,[sum(r[i] for r in sub) for i in [6,7,8]])
def reservoir():
    # Fixed post-switch 192 primary readings. Infer the law before opening a single ampoule.
    rows=[['family','i','truth','law','last_step','consumed','correct']]
    for f,i,s,b in samples(150,4):
        w=world(f,s)
        r=replay(w,'cycle_event',b,288,0)
        S=r[223][3]
        laws={(j+1)//2 for j in range(len(KEYS)) if (S>>j)&1}
        assert len(laws)==1
        law=next(iter(laws))
        used=0;truth=w[-1];estimate=0;last=224
        if law:
            x=0
            for t,(a,*_) in enumerate(r,1):
                x=(x*2+a)&63
                if t>224 and maskat(t,x)>>(2*law)&1:
                    # Actuator consumes the only unit. True physical deviation read independently.
                    base,t0,bad,src,(m,v,p,j),_=w
                    raw=int(src=='world' and t>=t0 and (x&m)==v and t%p==j)
                    used=1
                    estimate=2*law-raw;last=t;break
        assert estimate==truth
        rows.append([f,i,truth,law,last,used,int(estimate==truth)])
    save('resource',rows)
    print('one sample',sum(x[6] for x in rows[1:]),max(x[4] for x in rows[1:]),sum(x[5] for x in rows[1:]))
    weights=[]
    for rot,sign in itertools.product(range(64),range(2)):
        x=0;ids=[]
        for t in range(1,289):
            x=(x*2+(CYCLE[(t+rot)%64]^sign))&63
            if t>224:ids.append(t%6*64+x)
        weights.append(min(sum((h>>b)&1 for b in ids) for h in FORMS))
    print('min frequency in final window',min(weights))
    assert min(weights)>0
if __name__=='__main__':marks();reservoir()
