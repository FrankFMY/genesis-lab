"""Finite dynamical trials and interventions. Computation of M occurs only in the analysis."""
from common import *
def catalogue():
    ids=select();print('draws',ids)
    z=[];traces={}
    for b in (2,3):
        for i in ids if b==3 else range(32):
            for n in range(3,21 if b==3 else 7):
                t=orbit(i,n,b);p=t.pop('path')
                if b==3:
                    assert t['stable']==int(n%2==ids.index(i))
                    traces[f'{i}_{n}']=p
                z.append(dict(b=b,id=i,n=n,**t))
    dump('waves',traces);write('orbit',z)
    witness=[]
    for i in ids:
        used=set()
        for n in range(3,21):
            for p in traces[f'{i}_{n}']:
                used.update(5*int(x)+int(p[k-1])+int(p[(k+1)%n]) for k,x in enumerate(p))
        flags={int(r['id']):int(r['evenSignal']) for r in read('b3_n20')}
        for r in product(range(3),repeat=15-len(used)):
            it=iter(r);g=tuple(u if j in used else next(it)for j,u in enumerate(rule(i)))
            assert flags[num(g)]==int(i==ids[0])
            witness.append(dict(draw=i,template=''.join(str(u)if j in used else '*' for j,u in enumerate(rule(i))),id=num(g)))
    write('templates',witness)
    # Extra full-ring verification without reflection of every law that cleared 20.
    z=[]
    for r in read('b3_n20'):
        i,v=map(int,r.values()); periods=[];settles=[]
        for n in range(3,21):
            t=orbit(i,n)
            assert t['stable']==v^(n%2)
            periods.append(t['period']);settles.append(t['settle'])
        z.append(dict(id=i,evenSignal=v,maxPeriod=max(periods),maxSettle=max(settles)))
    write('survivors',z)
def parts(n,k=3):
    if n==0:yield ()
    for i in range(k,n+1):
        for p in parts(n-i,i):yield (i,)+p
def M(a):return sum(x//2 for x in a)
def fracEven(a):return Fraction(sum(x for x in a if not x%2),sum(a))
def show(a):return '+'.join(map(str,a))
def possibilities():
    rows=[];summary=[]
    for n in range(6,21):
        for tie in (0,1):
            z=[]
            for a,b in combinations(parts(n),2):
                if (M(a)==M(b))!=bool(tie):continue
                if M(a)<M(b):a,b=b,a
                x,y=fracEven(a),fracEven(b)
                L=x*(1-y);R=(1-x)*y;T=1-L-R
                rows.append(dict(n=n,A=show(a),B=show(b),ma=M(a),mb=M(b),pA=x,pB=y,left=L,right=R,tie=T))
                z.append((L,R,T))
            if not z:continue
            u,v,t=[sum(c)/len(z) for c in zip(*z)]
            summary.append(dict(n=n,equalM=tie,count=len(z),left=u,right=v,tie=t,score=u+t/2))
    write('mixtures',rows)
    for tie in (0,1):
        z=[r for r in summary if r['equalM']==tie]
        N=sum(d['count']for d in z)
        summary.append(dict(n='all',equalM=tie,count=N,**{k:sum(r['count']*r[k]for r in z)/N for k in ('left','right','tie','score')}))
        print(summary[-1])
    write('transfer',summary)
def faults():
    rows=[]
    for i in select():
        for n in range(3,15):
            o=orbit(i,n);x=o['path'];c=Counter()
            for step in range(n+1):
                u=tuple(map(int,x[step if step<o['tail'] else o['tail']+(step-o['tail'])%o['period']]))
                for j in range(n):
                    for y in range(3):
                        if y!=u[j]:
                            s=u[:j]+(y,)+u[j+1:]
                            v=orbit(i,n,init=s,limit=5000)
                            c['limit' if v is None else 'unsettled'if v['stable']==-1 else 'same' if v['stable']==o['stable'] else 'flipped']+=1
            rows.append(dict(id=i,n=n,N=sum(c.values()),**{k:c[k]for k in ('same','flipped','unsettled','limit')}))
    write('faults',rows)
    for i in select():print(i,[sum(q[k]for q in rows if q['id']==i)for k in ('N','same','flipped','unsettled','limit')])
def extra():
    out=[]
    for i in select():
        for n in range(3,17):
            c=[Counter()for j in range(n+1)]
            for s in product((0,1),repeat=n):
                v=orbit(i,n,init=s,limit=2000)
                c[sum(s)]['limit' if v is None else ('silent','signal','unsettled')[v['stable']]]+=1
                if i==4762177:
                    p=text(s);j=p.find('1')
                    test=bool(j>=0 and any(len(g)%2 for g in (p[j+1:]+p[:j]).split('1')))
                    assert v and v['stable']==int(test)
            for k,d in enumerate(c):
                assert sum(d.values())==comb(n,k)
                out.append(dict(id=i,n=n,k=k,N=sum(d.values()),**{a:d[a] for a in ('signal','silent','unsettled','limit')}))
    write('free',out)
    print('unsettled or truncated',sum(d['unsettled']+d['limit']for d in out))
if __name__=='__main__':catalogue();possibilities();faults();extra()
