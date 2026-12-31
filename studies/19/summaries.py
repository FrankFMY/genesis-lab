"""Grouped diagnostics. The independent unit is one whole start, never an address visit."""
from common import F,read,save
from itertools import groupby
from math import sqrt,comb
from statistics import mean,stdev
from collections import Counter

def wilson(x,n):
    z=1.959963984540054
    p=x/n
    v=z*sqrt(p*(1-p)/n+z*z/(4*n*n))
    return dict(zip(['low','high'],['%.10f'%((p+z*z/(2*n)+y)/(1+z*z/n))for y in [-v,v]]))

def target(world):
    return [0,world,world,2,0,2-world,2-world,2]

def by_life(rows):
    for i,rs in groupby(rows,lambda r:r['id']):
        life=list(rs)
        assert len(life)==3
        yield life

def score(mode,rows,ret=False,g=None):
    counts=Counter()
    for life in by_life(rows):
        counts['n']+=1
        passed=[True]*8
        for r in life:
            w=int(r['world'])
            if ret:
                obs=[None,int(r['p001']),None,None,None,None,int(r['p110']),None]
            elif g is None:obs=list(map(int,r['profiles']))
            else:
                vals=[int(r[f'w{j:03b}'])for j in range(8)]
                obs=[int(x>=-g)+int(x>g) if g else 2*int(x>0) for x in vals]
            counts['endpoints']+=obs[1]==w
            passed=[a and b==c for a,b,c in zip(passed,obs,target(w))]
        counts['primary']+=passed[1]
        counts['symmetric']+=passed[1] and passed[6]
        counts['path']+=all(passed[j] for j in (0,1,3))
        counts['complete']+=all(passed)
    n=counts['n']
    return dict(mode=mode,n=n,endpoints=counts['endpoints'],primary=counts['primary'],
                symmetric=counts['symmetric'],path='-' if ret else counts['path'],
                complete='-' if ret else counts['complete'],**wilson(counts['primary'],n))

def experiments():
    for m,rs in groupby(read('blocks'),lambda x:x['mode']):yield score(m,list(rs))
    yield score('return',read('return'),True)

def sensitivity():
    main=[r for r in read('blocks')if r['mode']=='trace3']
    for g in range(0,129,4):
        yield score('g'+str(g),main,g=g)

def costs():
    for w in [0,1,2,3]:
        samples=[]
        for life in by_life(read('budget')):
            sums=[F(0)]*3
            k=0
            for r in life:
                if w<3 and int(r['world'])!=w:continue
                k+=1
                n,d,a,b=[int(r[x])for x in ['n','broad','wrong16','broad_wrong16']]
                sums[0]+=F(n+d,2*n)
                sums[1]+=1-F(a-b,32*n)
                sums[2]+=1-F((n-d)*a,32*n*n)
            samples.append([s/k for s in sums])
        p,u,v=map(mean,zip(*samples))
        diffs=[row[1]-row[2] for row in samples]
        assert len(samples)==192
        yield dict(world='all' if w==3 else w,n=len(samples),check=p,control=u,random=v,
                   advantage=u-v,positive=sum(x>0 for x in diffs),sd='%.10f'%stdev(diffs))

def analytic():
    # At exactly 128 checked visits to a complete context under one fixed source.
    for p in (F(1,8),F(1,2),F(7,8)):
        for g in (16,32,48):
            bands=[F(0)]*3
            for x in range(129):
                j=int(2*x-128>=-g)+int(2*x-128>g)
                bands[j]+=comb(128,x)*p**x*(1-p)**(128-x)
            assert sum(bands)==1
            yield dict(prob=p,g=g,C0=bands[0],D=bands[1],C1=bands[2])

if __name__=='__main__':
    save('summary',experiments())
    save('gain',sensitivity())
    save('comparison',costs())
    save('binomial',analytic())
    save('interval',[dict(condition=r['condition'],n=r['n'],success=r['pass'],
         **wilson(int(r['pass']),int(r['n'])))for r in read('development') if int(r['age'])==512])
