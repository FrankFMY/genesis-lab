"""Model-based policy. The candidate noise families and probabilities are supplied.
No knowledge of actual mode. Memoization only stores results of deterministic histories."""
from functools import lru_cache
import math
from maplab import parity,save,BASE, HAM
import noisy
from collections import Counter

def belief(history):
    states=[]
    for mode in noisy.MODES:
        for s in range(16):
            seen={}
            w=15 if s==0 else 1
            for t,(q,c,y) in enumerate(history):
                err=parity(s&q)^y
                if mode=='clean' or (mode=='blind_A' and c==0):
                    if (y if mode=='blind_A' else err):w=0;break
                else:
                    key=(c,t//4 if mode=='burst' else q if mode=='route' else t)
                    if key in seen:
                        if seen[key]!=err:w=0;break
                    else:
                        seen[key]=err
                        w*=.08 if err else .92
            if w:states.append((mode,s,w,seen))
    return states

@lru_cache(maxsize=50000)
def decide(history):
    states=belief(history)
    total=sum(x[2] for x in states)
    prob=sum(w for m,s,w,e in states if s)/total
    t=len(history)
    if t==12:return prob
    # Use two hardware channels during the four baseline probes.
    if t<4:return BASE[t],t%2
    best=(-1,None)
    count=Counter((q,c) for q,c,_ in history)
    for c in (0,1):
        for q in range(1,16):
            joint=[[0.,0.],[0.,0.]]
            for m,s,w,e in states:
                bit=parity(s&q)
                if m=='blind_A' and not c:bit=0;err=0
                elif m=='clean':err=0
                else:err=e.get((c,t//4 if m=='burst' else q if m=='route' else t),.08)
                joint[bool(s)][bit]+=w*(1-err)
                joint[bool(s)][1-bit]+=w*err
            # expected conditional variance reduction of existence of a second sheet
            val=sum((joint[1][k]-prob*(joint[0][k]+joint[1][k]))**2/
                    (joint[0][k]+joint[1][k]+1e-30) for k in (0,1))/total
            key=(val,-count[q,c],-q.bit_count(),-q,-c)
            if best[1] is None or key>best[0]:best=(key,(q,c))
    return best[1]

def agent(kind,cost):
    h=()
    for t in range(12):
        if kind=='paired':q,c=(HAM+[14,3,5,9,15])[t],t%2
        else:q,c=decide(h)
        y=yield q,c
        h+=((q,c,int(y)),)
    return decide(h)

def main():
    raw=[['phase','policy','seed','mode','s','score','cost','set','conservative']]
    out=[['phase','policy','mode','n','q','correct','fn','fp','miss','amb','wrong_singleton','mean_cost','guard_miss','guard_amb','guard_wrong']]
    for pol in ['diagnose','paired','model']:
        cal=[noisy.run(i,pol,controller=agent if pol!='diagnose' else None) for i in range(400000,402000)]
        threshold=sorted(1-x[5] if x[2] else x[5] for x in cal)[1900]
        for phase,start,num in [('fresh',500000,4000),('mirror',600000,2000)]:
            data={}
            for seed in range(start,start+num):
                v=noisy.run(seed,pol,phase=='mirror',True,agent if pol!='diagnose' else None)
                _,_,s,m,_,p,cost,_,trace=v
                guess=p>.5
                truth=str(int(bool(s)))
                ans=''.join(str(i) for i,r in enumerate((p,1-p)) if r<=threshold)
                guard='01' if not any(z[2] for z in trace) or not ans else ans
                raw.append([phase,pol,seed,m,s,p,cost,'S'+ans,'S'+guard])
                for name in ['all',m]:
                    a=data.setdefault(name,Counter())
                    a.update(n=1,ok=int(guess==bool(s)),fn=int(bool(s) and not guess),fp=int(guess and not s),
                             miss=int(truth not in ans),amb=int(len(ans)!=1),wrong=int(len(ans)==1 and ans!=truth),
                             cost=cost,gm=int(truth not in guard),ga=int(len(guard)!=1),gw=int(len(guard)==1 and guard!=truth))
            for name,a in data.items():
                out.append([phase,pol,name,a['n'],threshold,a['ok'],a['fn'],a['fp'],a['miss'],a['amb'],a['wrong'],a['cost']/a['n'],a['gm'],a['ga'],a['gw']])
            print(out[-len(data)],flush=True)
    save('fresh',raw)
    save('fresh_summary',out)
if __name__=='__main__':main()
