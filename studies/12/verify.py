"""Audit raw samples and short cases, including cross-checks of independent algorithms."""
from model import *
def verify_A():
    for run,total,back in [(0,10,231),(1,23,243)]:
        a=read(f'A{run}.csv');assert len({(r['batch'],r['trial']) for r in a if r['sign']==1})==total
        assert len({(r['batch'],r['trial']) for r in a if r['sign']==-1})==back
        for r in a:
            f,g=r['f'],r['g']
            @lru_cache(None)
            def evolve(x,z=None):return direct(x,f,g,zrep=z)
            x=canon(r);base=history(x,evolve,63)
            assert all(shape(x,i) not in [14,17] for i in range(16))
            assert all(shape(u)==r['target'] for u in base[32:])
            for k,mode in enumerate(('natural','tape')):
                count=0
                for l,t in enumerate([32,40,48]):
                    for j in range(5):
                        y=perturb(base[t],1<<j);ok=True
                        for h in range(1,16):
                            y=evolve(y,(y[1]&~31)|(base[t+h-1][1]&31) if k else None)
                            if h>=8:ok&=shape(y)==r['target']
                        count|=int(ok)<<(5*l+j)
                assert count==r[mode]
    a=read('challenges.csv',False)
    assert len(a)==59 and sum(r['full']=='1' for r in a)==40
    assert all(r['forever']=='5' for r in a)
    p=load('pulse.json');a=tuple(p['background'])
    for j in [0,1,2,4,8,16]:
        x=perturb(a,j)
        for c in p['blind']+[0]*4:
            x=direct(x,5462,22643,zrep=(x[1]&~31)|((a[1]^c)&31))
        assert x==a
    print('A and replay controls verified')
def verify_CG():
    for name in ['C','G']:
        records=load(name+'_witness.json')
        for d in records:
            r=d['r'];f=r['f'];g=r['g'];base=history(canon(r),lambda x:direct(x,f,g),63)
            assert all(shape(base[0],j) not in (14,17) for j in range(16))
            assert all(shape(x)==r['target'] for x in base[32:])
            if name=='C':
                assert all(direct((base[32][0]^m,base[32][1]),f,g)[0]&31==r['target'] for m in (0,32,1<<15,32|(1<<15)))
            else:
                assert d['normal']==[list(v) for v in base[32:48]]
                for w in d['examples']:
                    y=base[32];k=w['src']=='z';pos=w['position']
                    x=(y[0]^(0 if k else 1<<pos),y[1]^(1<<pos if k else 0))
                    path=history(x,lambda u:direct(u,f,g),15)
                    assert all(shape(u)==r['target'] for u in path)
                    assert [list(v) for v in path]==w['trace']
        if name=='C':assert len(records)==29 and sum(r['stats']['all_forever'] for r in records)==26
        else:assert len(records)==157 and sum(bool(r['stats']['safe_need']&511) for r in records)==31
    a=[t for t in read('coverage.csv') if not t['horizon']]
    assert (sum(r['actual'] for r in a),sum(r['best'] for r in a))==(194,122)
    print('C and G verified')
def verify_D():
    for n in (4,5,6):
        a,b=[{(r['f'],r['g']) for r in read(f'{name}{n}.csv')} for name in ('exact','audit')]
        assert a==b and len(a)==(1084 if n==6 else 0)
    cases=read('agency.csv')
    assert len(cases)==1506
    for r in cases:
        assert r['never']==4 and r['hard']==2
        f,g=r['f'],r['g']
        @lru_cache(None)
        def advance(x):return direct(x,f,g,6)
        for a,b in [('sa','za'),('sb','zb')]:
            t=r[a],r[b];assert advance(t)==t
            for i in range(6):
                u=perturb(t,1<<i)
                for _ in range(8):u=advance(u)
                assert u==t
                u=perturb(t,1<<i)
                if (r['sa']^r['sb'])>>i&1:
                    seen=set()
                    while u not in seen:
                        seen.add(u);u=direct(u,f,g,n=6,zrep=t[1]);assert u[0]!=t[0]
    assert len(set((r['f'],r['g']) for r in cases if r['disjoint']==2))==188
    assert sum(r['sacrifice'] for r in cases)==0
    print('D, F and the exact law sets verified')
def verify_H():
    a=read('backward.csv',False);b=read('survival.csv',False)
    assert len(a)==56
    errors=[]
    for r in b:
        if r['ticks']!='256' or r['deadline']!='4':continue
        d={int(v['z']):float(v['success']) for v in a if all(v[k]==r[k] for k in ['pct','exposed','home'])}
        errors.append(abs(d.pop(-1)-float(r['natural'])))
        errors.append(abs(max(d.values())-float(r['best'])))
        errors.append(abs(d[60 if r['home']=='A' else 36]-float(r['baseline'])))
    assert max(errors)<1.e-11
    for target in (3,27):
        assert sum(r['count'] for r in read('words.csv') if r['target']==target)==64**4
        assert len(read(f'safe{target}.csv'))==(342 if target==3 else 2)
    assert read('overlap.csv')[-1]['candidates']==0
    # Certify clock 22,52. Whenever only one shock arrives it rejoins the clean orbit
    # by 3. Check all possible phases, including the preceding healthy gap.
    from certificate import block
    for t0 in (0,1):
        for j in range(6):
            x=[3,33][t0];miss=t0;joined=False
            for t in range(8):
                x=block(x^(1<<j if t==0 else 0),[22,52][(t+t0)%2],5476,6)
                if t<3 and x==[33,3][(t+t0)%2]:joined=True
                miss=0 if x==3 else miss+1;assert miss<4
            assert joined
    print('H and J checked. Largest absolute forward/backward difference',max(errors))
def verify_KL():
    r=read('repeated.csv')
    assert len(r)==800 and sum(z['forever'] for z in r)==60824
    expected=Counter();total=0
    for z in read('spacings.csv',False):
        h,p=int(z['tail']),int(z['period']);seq=list(map(int,z['values'].split()))
        assert len(seq)==h+p
        def mask(t):return seq[t] if t<h else seq[h+(t-h)%p]
        alltrue=511
        for t in range(1,len(seq)+1):alltrue&=mask(t)
        assert alltrue==int(z['mask'])
        total+=alltrue.bit_count()
        for d in range(1,41):expected[(int(z['phase']),d)]+=mask(d).bit_count()
    assert total==1392 and all(expected[(v['phase'],v['gap'])]==v['forever'] for v in r)
    u=read('switches.csv');a=read('agency.csv')
    assert len(a)==len(u)==1506
    assert len({(v['f'],v['g'])for v in u if v['toggle']<7})==156
    assert sum(v['toggle']<7 for v in u)==188 and min(v['toggle']for v in u)==2
    assert max(r['hidden_robust']for r in a)==10
    assert not any(v['noncopy'] and v['distinct'] for v in a)
    assert sum(v['toggle']<7 and w['distinct']for v,w in zip(u,a))==16
    assert len({(v['f'],v['g'])for v in u if min(v['a2b'],v['b2a'])==1})==80
    for k,n in [('flipgoal',92),('zero_near',108)]:
        assert len({(r['f'],r['g'])for r in a if r[k]==(2 if k=='flipgoal' else 1)})==n
    from robust import basin,robust
    assert read('basins.csv')==[basin(k,True)for k in (1,2)]
    assert read('radius.csv',False)==[{j:str(b)for j,b in u.items()}for k in (1,2,3,4,5,20,100)for u in robust(k)]
    best=read('periodic.csv',False)
    for t,x,y in [('3','22','52'),('27','10','32')]:
        top=max([r for r in best if r['target']==t],key=lambda r:float(r['p05']))
        assert (top['first'],top['second'])==(x,y)
    print('K and L checked. Open-loop optima at 5% confirmed from table.')
if __name__=='__main__':
    assert __debug__
    verify_A();verify_CG();verify_D();verify_H();verify_KL()
