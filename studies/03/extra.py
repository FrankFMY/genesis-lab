"""Exploratory studies after the primary run."""
from worlds import *
from pathlib import Path
from analyze import save
import math,json
from agent import learner
from collections import Counter
import csv
root=json.loads(Path('draw.json').read_text())['seed']
def db(n):
    a=[0]*(n+1)
    out=[]
    def visit(t,p):
        if t>n:
            if n%p==0:out.extend(a[1:p+1])
        else:
            a[t]=a[t-p]
            visit(t+1,p)
            for i in range(a[t-p]+1,2):
                a[t]=i
                visit(t+1,t)
    visit(1,1)
    return tuple(out)
def trigger(pattern,k):
    c=[0]*len(pattern)+[1]
    g=[]
    for i in range(len(c)):
        row=[]
        for a in range(k):
            w=pattern[:i]+(a,)
            row.append(max(j for j in range(len(c)) if not j or w[-j:]==pattern[:j]))
        g.append(row)
    return c,g

def detector(k,alphabet,stream,limit):
    # Prior: a single trigger of length 1..14, or a constant lamp.
    spent=0
    obs=yield stream
    spent+=1+len(stream)
    first=next((i for i,b in enumerate(obs) if b!=obs[0]),None)
    if first is None:return ((obs[0],),((0,)*k,)),spent
    for j in range(1,min(14,first)+1):
        p=stream[first-j:first]
        assert spent+j+1<=limit
        rsp=yield p
        spent+=j+1
        if rsp[-1]!=obs[0]:
            c,g=trigger(p,k)
            return ([x^obs[0] for x in c],g),spent
    raise AssertionError
def probe():
    controls=[('cycle12',db(12),5000),('cycle14',db(14),17000)]
    for name,w,_ in controls:
        d=12 if name=='cycle12' else 14
        assert len(w)==2**d==len({(w+w)[i:i+d] for i in range(len(w))})
    rows=[['sample','i','world_seed','length','method','exact','cost']]
    fixed=[int(r['world_seed']) for r in csv.DictReader(open('test.csv')) if r['family']=='rare' and r['buttons']=='2' and r['policy']=='target' and r['budget']=='5000' and r['exact']=='0']
    rr=random.Random(root+1)
    for group,worlds in [('failures',fixed),('fresh',[rr.getrandbits(128) for _ in range(600)])]:
        for i,s in enumerate(worlds):
            w,tag=make('rare',s)
            rng=random.Random(s+1)
            for name,cycle,cap in controls:
                start=rng.randrange(len(cycle))
                flip=rng.randrange(2)
                stream=tuple(cycle[(start+t)%len(cycle)]^flip for t in range(cap-121))
                model,cost=execute(detector(2,2,stream,cap),w)
                rows.append([group,i,s,len(tag),name,int(witness(w,model,2) is None),cost])
            stream=tuple(rng.randrange(2) for _ in range(4879))
            model,cost=execute(detector(2,2,stream,5000),w)
            rows.append([group,i,s,len(tag),'random_long',int(witness(w,model,2) is None),cost])
            m,cost,*_=execute(learner(2,5000,'target',s+2),w)
            rows.append([group,i,s,len(tag),'target',int(witness(w,m,2) is None),cost])
    save('rare',rows)
    for group in ('failures','fresh'):
        print(group,Counter(r[4] for r in rows[1:] if r[0]==group and r[5]))
def trap():
    # Locked test episodes: only the full d-bit word produces a reply; wrong choices are irreversible.
    rows=[['length','reset_cost','budget','distinct_attempts','hits','total','random_with_replacement_expected']]
    for d in [5,8,10,12,14]:
        n=1<<d
        order=list(range(n));random.Random(root+d).shuffle(order)
        for reset in [0,10,100,1000,10000]:
            b=5000
            attempts=(b+reset)//(d+reset)
            found=set(order[:attempts])
            hits=sum(x in found for x in range(n))
            rows.append([d,reset,b,len(found),hits,n,1-(1-1/n)**attempts])
    save('trap',rows)
def delayed():
    # Passive: Y[t] copies U[t-d], X=U, under both mechanisms.
    # Active: X supplied independently, Y either follows X or still follows U.
    # independent random signs and 15 percent noise; 64 candidate lags
    rr=random.Random(root+99)
    data=[['run','pairs','policy','truth','delay','estimate','largest','threshold','call','exact_delay']]
    summary=[['pairs','policy','n','hits','false','true_correct_delay','forced_null_rejections']]
    for n in (16,32,64,128):
        r=next((j for j in range(n+1) if 64*sum(math.comb(n,i) for i in range(j,n+1))/2**n<=.01),n+1)
        for mode in ('passive','periodic','randomized'):
            hits=false=exact=0
            for i in range(600):
                d=rr.randrange(1,65)
                u=rr.getrandbits(n+64)
                x=u if mode=='passive' else (int('01'*((n+64)//2),2) if mode=='periodic' else rr.getrandbits(n+64))
                err=sum(int(rr.random()<.15)<<j for j in range(n))
                mask=(1<<n)-1
                for truth in (0,1):
                    y=(((x if truth else u)>>d)&mask)^err
                    matches=[n-(((x>>j)&mask)^y).bit_count() for j in range(1,65)]
                    best=max(matches)
                    unique=matches.count(best)==1
                    est=1+matches.index(best) if unique else 0
                    call=best>=r
                    ok=truth and call and est==d
                    if truth:hits+=call;exact+=ok
                    else:false+=call
                    data.append([i,n,mode,truth,d,est,best,r,int(call),int(ok)])
            summary.append([n,mode,600,hits,false,exact,'invalid_null' if mode=='passive' else 'valid_null'])
    save('lag',data);save('lag_summary',summary)
    print(summary)
if __name__=='__main__':probe();trap();delayed()
