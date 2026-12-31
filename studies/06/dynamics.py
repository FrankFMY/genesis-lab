"""Iteration protocols for a self-consistency equation, not physical time travel."""
from decision import *
import numpy as np
from pathlib import Path
import csv
def step(x,y,i):
    return x^((x^y)&(1<<i))
def sweep(g,x,p):
    for i in p:x=step(x,g[x],i)
    return x
def fate(g,x):
    seen={}
    while x not in seen:
        seen[x]=len(seen)
        x=g[x]
    return (len(seen)-seen[x],seen[x])
def hitting(g):
    roots=[x for x in X if g[x]==x]
    assert len(roots)==1
    r=roots[0]
    reach={r}
    for _ in X:
        reach|={x for x in X if any(step(x,g[x],i) in reach for i in R)}
    if len(reach)!=8:return None
    A=np.eye(8);b=np.ones(8);b[r]=0.
    for x in X:
        if x!=r:
            for i in R:A[x,step(x,g[x],i)]-=1/3
    return np.linalg.solve(A,b)
@lru_cache(None)
def details(g):
    fates=[fate(g,x) for x in X]
    fail=sum(v[0]!=1 for v in fates)
    sweeps=[tuple(sweep(g,x,p) for x in X) for p in permutations(R)]
    bad=sum(fate(s,x)[0]!=1 for s in sweeps for x in X)
    exp=hitting(g)
    return (fail,max(t[0] for t in fates),max(t[1] for t in fates),bad,float(max(exp)) if exp is not None else -1.)
def main():
    buckets=co.defaultdict(co.Counter)
    with open('dynamics.csv','w',newline='') as h:
        out=csv.writer(h);out.writerow(['law_id','group','functions','synchronous_bad_starts','longest_period','max_tail','sequential_bad_pairs','random_max_mean'])
        for j,w in enumerate(W):
            group='fixed' if fixed(w) else ('dynamic' if j<len(C) else 'no_first')
            stats=buckets[group]
            for f,m in zip(product(range(4),repeat=3),maps):
                g=tuple(w[m[x]] for x in X)
                fail,per,tail,bad,worst=details(g)
                out.writerow([j,group,''.join(map(str,f)),fail,per,tail,bad,round(worst,8)])
                stats['profiles']+=1
                stats['with_cycle']+=int(fail>0)
                stats['bad_starts']+=fail
                stats['period']=max(stats['period'],per)
                stats['tail']=max(stats['tail'],tail)
                stats['sequential_bad']+=bad
                stats['random_not_sure']+=int(worst<0)
                stats['max_expected']=max(stats['max_expected'],round(worst,8))
    print(buckets)
    Path('dynamics.json').write_text(json.dumps(buckets,indent=2))
if __name__=='__main__':main()
