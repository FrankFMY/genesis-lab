from walker import walk
from genesis import save
import random,statistics
from collections import Counter

def build(n,seed,family):
    rng=random.Random(seed)
    order=list(range(n))
    rng.shuffle(order)
    g=[None]*n
    for i,site in enumerate(order):
        nxt=order[(i+1)%n]
        other={'return':order[0],'cycle':nxt,'trap':order[-1],'mixed':rng.randrange(n)}[family]
        g[site]=rng.sample([nxt,other],2)
    if family=='trap':
        g[order[-1]]=[order[-1]]*2
    return g,order[0]

def simulate(g,start,cap,budget,random_policy,seed):
    # World state is (sites with writable registers, position, controller state).
    tags=[0]*len(g)
    pos=start
    brain=walk(cap,random_policy,seed)
    next(brain)
    for t in range(budget+1):
        try:
            label,move=brain.send(tags[pos])
        except StopIteration as e:
            m=e.value
            if m is None:
                return 'abstain',t
            valid=(len(m)==len(g) and 0 not in tags and
                   all(m[tags[i]-1]==[tags[j] for j in g[i]] for i in range(len(g))))
            return ('exact' if valid else 'wrong'),t
        if t==budget:
            return 'timeout',t
        if label:
            assert tags[pos]==0 and 1<=label<=cap
            tags[pos]=label
        pos=g[pos][move]

if __name__=='__main__':
    rows=[['family','n','seed','policy','budget','result','moves']]
    out=[['family','n','policy','trials','budget','exact','abstain','wrong','timeout','median_capped']]
    for family in ['mixed','return','cycle','trap']:
        for n in [8,16,32]:
            for policy in ['active','random']:
                cnt=Counter()
                costs=[]
                for i in range(100):
                    g,s=build(n,i,family)
                    budget=2*n*n
                    status,t=simulate(g,s,32,budget,policy=='random',20000+i)
                    cnt[status]+=1
                    costs.append(t)
                    rows.append([family,n,i,policy,budget,status,t])
                out.append([family,n,policy,100,budget,cnt['exact'],cnt['abstain'],cnt['wrong'],cnt['timeout'],statistics.median(costs)])
    save('directed_runs',rows)
    save('directed_summary',out)
