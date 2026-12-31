"""The fixed-state classification, localized return, retimed impulses and temporal limits."""
from model import *
import numpy as np
F,G=5462,22643
r=next(r for r in source() if r['f']==F and r['p']==3)
def step(x):return go(x,F,G)
a=history(canon(r),step,32)[-1]
assert a==(46641,18762)
M=[0,1,2,4,8,16]
def record():
    x=[perturb(a,m) for m in M]
    paths=[history(y,step,6) for y in x]
    pulses=[[z^a[1] for s,z in y] for y in paths]
    def path(u,seq):
        states=[u]
        for c in seq:
            u=go(u,F,G,zrep=(u[1]&~31)|((a[1]^c)&31));states.append(u)
        return states
    def loss(track):return [int(y==a) for y in track]
    baseline=[path(y,[0]*6) for y in x]
    corr=[[int(path(y,seq)[-1]==a) for seq in pulses] for y in x]
    first=[next(i for i,v in enumerate(y) if v==a) for y in paths]
    assert first==[0,4,3,2,3,4]
    nohit=perturb(a,4)
    for i in [0,4]:
        for y in [a,nohit]:
            assert path(y,[i])[-1][0]==perturb(y,i)[0]
    # Obeying the natural pulse after a signal replacement and the permanently cut tape are different tests.
    ablation=[]
    for j in range(1,6):
        w=paths[j];t=first[j]-1
        z=go(w[t],F,G,zrep=a[1])
        ablation.append(dict(flip=j-1,when=t,immediate=int(z==a),rejoin=next((k for k,v in enumerate(history(z,step,16)) if v==a),-1)))
    # Search for a fixed blind 5-line program. Same near environment in all six trials.
    @lru_cache(None)
    def turn(w,c):return go(w,F,G,zrep=(w[1]&~31)|((a[1]^c)&31))
    win=None
    for d in range(1,5):
        for seq in product(range(32),repeat=d):
            good=True
            for y in x:
                for c in seq:y=turn(y,c)
                for t in range(4):y=turn(y,0)
                if y!=a:good=False;break
            if good:win=seq;break
        if win:break
    print('blind',win,'cache',turn.cache_info())
    if win:assert all(path(y,list(win)+[0]*4)[-1]==a for y in x)
    save('pulse.json',dict(example=r,background=a,start=canon(r),traces=paths,blocked=baseline,pulses=pulses,matrix=corr,times=first,single_block=ablation,blind=win))
    # Exact return times after second disturbance, 25 ordered pairs with replacement.
    scores=[]
    for gap in range(0,9):
        hist=Counter()
        for i,j in product(M[1:],repeat=2):
            u=perturb(history(perturb(a,i),step,gap)[-1],j)
            ts=history(u,step,128)
            hist[next((k for k,v in enumerate(ts) if v==a),-1)]+=1
        scores.append(dict(gap=gap,pairs=25,by4=sum(v for k,v in hist.items() if 0<=k<=4),by16=sum(v for k,v in hist.items() if 0<=k<=16),by128=25-hist[-1]))
    write('sequence.csv',scores)
    defects=[]
    for j in range(1,11):
        ar=[]
        for loc in combinations(range(10),j):
            ss=sum(1<<k for k in loc if k<5);zz=sum(1<<(k-5) for k in loc if k>=5)
            v=(a[0]^ss,a[1]^zz)
            pre,C,_=orbit(v,step,1024)
            t=(len(pre) if C==[a] else (-1 if C else -2))
            ar.append(dict(s=ss,z=zz,n=j,t=t))
        defects+=ar
    write('defects.csv',defects)
def gap(s,i,n):
    if s>>i&1 and not (s>>((i+1)%n)&1):
        for j in range(1,n):
            if s>>((i+j+1)%n)&1:return j
    return 0
def check(n):
    T=set();data=Counter()
    for s in range(1,1<<n):
        if any((s>>i&1) and ((s>>((i+1)%n)&1)+(s>>((i-1)%n)&1)!=1) for i in range(n)):continue
        L={i:gap(s,i,n) for i in range(n)}
        if max(L.values())>4:continue
        z=(rot(s,1,n)|rot(s,-1,n))&~s
        x=(s,z);T.add(x)
        def st(y):return go(y,F,G,n)
        assert st(x)==x
        indexes=[]
        for p,k in L.items():
            if k!=3:continue
            indexes.append(p)
            xx=(rot(s,-p,n),rot(z,-p,n))
            for j in range(5):
                v=history(perturb(xx,1<<j),st,4)
                assert [tuple(a^b for a,b in zip(w,xx)) for w in v]==diffs[j]
                data['checks']+=1
        for p,q in combinations(indexes,2):
            if (q-p)%n<=5 or (p-q)%n<=5:continue
            for i,j in product(range(5),repeat=2):
                v=history(perturb(x,(1<<((p+i)%n))|(1<<((q+j)%n))),st,4)
                assert v[-1]==x;data['paired']+=1
    if n<=10:
        def fixed():
            for s in range(1<<n):
                for z in range(1<<n):
                    if layer(s,z,F,n)==s and layer(z,s,G,n)==z:yield s,z
        assert T==set(fixed())
    return dict(n=n,brute=int(n<=10),fixed=len(T),single=data['checks'],double=data['paired'])
diffs=[[(s^a[0],z^a[1]) for s,z in history(perturb(a,i),step,4)] for i in M[1:]]
def random_blocks():
    rng=np.random.default_rng(3145881902);tests=[]
    for k in (3,8,24,64,256):
        total=0;paired=0;allchecks=0
        for j in range(400):
            seq=list(map(int,rng.integers(1,5,size=k)));seq[0]=3
            word=''.join('11'+'0'*v for v in seq);n=len(word);s=int(word[::-1],2);z=(rot(s,1,n)|rot(s,-1,n))&~s
            x=(s,z);st=lambda v:go(v,F,G,n)
            assert st(x)==x
            L=[i for i in range(n) if gap(s,i,n)==3];mut=[]
            for p in L:
                if all(min((p-q)%n,(q-p)%n)>5 for q in mut):mut.append(p)
            err=sum(1<<((q+int(rng.integers(5)))%n) for q in mut)
            assert history(perturb(x,err),st,4)[-1]==x
            total+=len(mut);paired+=len(mut)>1;allchecks+=n
        tests.append(dict(blocks=k,rings=400,sites=allchecks,nonadjacent_faults=total,multi=paired))
    write('multi.csv',tests)
def density(n,num=100000):
    m=np.uint64((1<<n)-1);rng=np.random.default_rng([600146828,n]);s,z=rng.integers(0,2**n,(2,num),dtype=np.uint64)
    def l(x):return ((x<<1)|(x>>(n-1)))&m
    def rr(x):return (x>>1)|((x&1)<<(n-1))
    def motif(x):
        d=rr(x);return (x&~d&~rr(d)&~rr(rr(d))&rr(rr(rr(d))))!=0
    def fast(s,z):
        # f: z on 000, 0 on 111 and not z otherwise.
        L,R=l(s),rr(s);A=~(L|s|R);B=(L&s&R)
        t=(A&z)|(~(A|B|z)&m)
        L,R=l(z),rr(z)
        v=np.zeros_like(z)
        for k in range(16):
            if G>>k&1:v|=(L if k&8 else ~L)&(z if k&4 else ~z)&(R if k&2 else ~R)&(s if k&1 else ~s)
        return t,v&m
    start=motif(s)
    for i in range(64):
        if i==0:
            samples=list(zip(s[:64],z[:64]));u,v=fast(s,z)
            assert all(go((int(i),int(j)),F,G,n)==(u[k],v[k]) for k,(i,j) in enumerate(samples))
        s,z=fast(s,z)
    u,v=fast(s,z);fixed=(s==u)&(z==v);end=motif(s)&fixed
    return dict(n=n,num=num,absent=int((~start).sum()),fixed=int(fixed.sum()),fixed_motif=int(end.sum()),born=int((end&~start).sum()))
def other():
    ctrl=[]
    for k in [1,2,3,4]:
        u=('1'+'0'*k+'1')*4;n=len(u);s=int(u[::-1],2);z=(rot(s,1,n)|rot(s,-1,n))&~s;x=(s,z)
        for j in range(k+2):
            for cut in [0,1]:
                y=perturb(x,1<<j);st=lambda w:go(w,F,G,n,zrep=z if cut else None)
                t=next((i for i,v in enumerate(history(y,st,64)) if v==x),-1)
                ctrl.append(dict(gap=k,site=j,cut=cut,return64=t))
    write('other_gaps.csv',ctrl)
if __name__=='__main__':
    record();random_blocks();other()
    write('density.csv',[density(n) for n in (16,32,64)])
    write('tiling.csv',[check(n) for n in range(3,18)])
