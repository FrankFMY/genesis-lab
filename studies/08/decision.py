from ports import *
import random,sys
from fractions import Fraction
G=list(gen());ys=[int(not first(g)) for g in G];full=(1<<len(G))-1
N=sum(1<<j for j,y in enumerate(ys) if y)
Q=settings(3,[3,5,6])
def obs(g,j):
    mu,x=Q[j%12]
    if j<12:return query(g,mu,x)
    return int(bool(g[x]&(7^mu)))
V=[[obs(g,i) for i in range(24)] for g in G]
def parts(i):
    d=co.defaultdict(int)
    for k,row in enumerate(V):d[row[i]]|=1<<k
    return tuple(d[v] for v in sorted(d))
A=[parts(i) for i in range(24)]
def split(s,i):
    return [s&x for x in A[i] if s&x]
def maskclass(s):
    if s&N==0:return 0
    if s&N==s:return 1
    return 2
def optimize(available,balance=False):
    weights=(8,85) if balance else (1,1)
    choice={};marks=[0,0]
    @ft.lru_cache(None)
    def score(s,sensor):
        n=(s&N).bit_count()*weights[1];c=(s&~N).bit_count()*weights[0]
        total=n+c;cost,act=min((n*100,-3),(c*100,-2),(total*10,-1))
        if cost:
            for i in range(24 if sensor else 12):
                fee=1 if i<12 else 4
                if fee*total>=cost:continue
                branches=split(s,i);marks[0]+=1
                if len(branches)==1:continue
                marks[1]+=1
                value=fee*total+sum(score(b,sensor and i<12) for b in branches)
                if value<cost:cost,act=value,i
        choice[s,sensor]=act
        return cost
    result=score(full,available)
    w=sum(weights[y] for y in ys);allres=[]
    for j,row in enumerate(V):
        s=full;extra=available;steps=[];normal=paid=0
        while (a:=choice[s,extra])>=0:
            s=next(x for x in split(s,a) if x>>j&1)
            if a>=12:assert extra;paid+=1;extra=False
            else:normal+=1
            steps.append(str(a))
        dec=a+3;wrong=int(dec!=2 and dec!=ys[j])
        loss=normal+4*paid+100*wrong+10*int(dec==2)
        allres.append(dict(id=j,balanced=int(balance),allowed=int(available),truth=ys[j],path=' '.join(steps),normal=normal,
                           extra=paid,answer=dec,wrong=wrong,total=loss))
    assert sum(weights[r['truth']]*r['total'] for r in allres)==result
    summary=dict(balanced=int(balance),allowed=int(available),states=len(choice),checks=marks[0],informative=marks[1],
       loss=float(Fraction(result,w)),wrong=sum(r['wrong'] for r in allres),abstain=sum(r['answer']==2 for r in allres),
       ordinary=sum(r['normal'] for r in allres),special=sum(r['extra'] for r in allres),
       maximum=max(r['normal']+r['extra'] for r in allres))
    print(summary,flush=True)
    return summary,allres
def guarantee():
    @ft.lru_cache(None)
    def can(s,extra,d):
        if maskclass(s)<2:return True
        if d==0:return False
        for i in range(24 if extra else 12):
            group=split(s,i)
            if len(group)>1 and all(can(x,extra and i<12,d-1) for x in group):return True
        return False
    return next(d for d in range(1,14) if can(full,True,d))
def shuffle_control():
    r=random.Random(json.load(open("seeds.json"))['agents']);rows=[]
    for rep in range(128):
        order=list(range(12));r.shuffle(order)
        t=0;ok=0;further=0
        for j in range(len(G)):
            s=full
            for i in order:
                s=next(x for x in split(s,i) if x>>j&1);t+=1
                if maskclass(s)!=2:ok+=1;break
            else:
                assert any(all(maskclass(x)!=2 for x in split(s,i)) for i in range(12,24))
                further+=1
        rows.append(dict(rep=rep,steps=t,ok=ok,more=further,ordinary_policy=(t+further*10)/len(G),extra_policy=(t+further*4)/len(G)))
    return rows
if __name__=="__main__":
    stats=[];data=[]
    for a,b in it.product([False,True],repeat=2):
        s,j=optimize(a,b);stats.append(s);data.extend(j)
    save('policies.csv',stats);save('choices.csv',data)
    t=shuffle_control();save("shuffle.csv",t)
    md=guarantee()
    Path("cost.json").write_text(json.dumps(dict(minimax=md,shuffle=[float(np.mean([x[k] for x in t])) for k in ['ordinary_policy','extra_policy']]),indent=2)+'\n')
    print(Path("cost.json").read_text())
