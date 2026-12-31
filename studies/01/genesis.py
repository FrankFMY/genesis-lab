"""Genesis 1.0, stdlib Python 3.10+. Run from project directory."""
from itertools import permutations, product
from collections import Counter
import csv, random, statistics, math
from observer import explore

def graph(a,b):
    return tuple(zip(a, map(a.index,range(len(a))), b, map(b.index,range(len(b)))))

def canonical(g,c):
    ids={0:0}
    queue=[0]
    out=[]
    for i in queue:
        for j in g[i]:
            if j not in ids:
                ids[j]=len(ids)
                queue.append(j)
        out.append((c[i],tuple(ids[j] for j in g[i])))
    return tuple(out)

def signature(g,c):
    # All words, exact Moore minimization by partition refinement.
    labs=c
    while True:
        ids={}
        new=[]
        for i,row in enumerate(g):
            k=(labs[i],tuple(labs[j] for j in row))
            new.append(ids.setdefault(k,len(ids)))
        if len(set(new))==len(set(labs)):
            break
        labs=new
    reps=[new.index(j) for j in range(len(ids))]
    return canonical([tuple(new[k] for k in g[i]) for i in reps],[c[i] for i in reps])

def passive(g,c):
    i=0
    word=[]
    for _ in range(12): # periods <=4, lcm=12
        word.append(c[i])
        i=g[i][0]
    return tuple(word)

def save(name,rows):
    with open(name+'.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerows(rows)

def exact():
    worlds=set()
    for n in range(1,5):
        for a,b in product(permutations(range(n)),repeat=2):
            g=graph(a,b)
            if len(canonical(g,[0]*n))==n:
                for c in product(range(2),repeat=n):
                    worlds.add(canonical(g,c))
    rows=[['n','protocol','worlds','signatures','singleton','largest','bits_left']]
    raw=[['world','n','passive','active','marked','color','transitions']]
    lookup=[{} for _ in range(3)]
    groups={}
    for idx,w in enumerate(sorted(worlds)):
        c,g=zip(*w)
        keys=[passive(g,c),signature(g,c),signature(g,tuple((v,i==0) for i,v in enumerate(c)))]
        labels=[d.setdefault(k,len(d)) for d,k in zip(lookup,keys)]
        raw.append([idx,len(g),*labels,''.join(map(str,c)),repr(g)])
        for n in [len(g),'all']:
            for prot,k in zip(['A_only','all_moves','all_moves_mark'],keys):
                groups.setdefault((n,prot),Counter())[k]+=1
    for (n,p),cnt in groups.items():
        total=sum(cnt.values())
        rows.append([n,p,total,len(cnt),sum(x==1 for x in cnt.values()),max(cnt.values()),
                     sum(x*math.log2(x) for x in cnt.values())/total])
    save('classes',raw)
    save('exact',rows)
    print(rows[-3:],flush=True)
    return rows

def draw(n,rng):
    while True:
        g=graph(rng.sample(range(n),n),rng.sample(range(n),n))
        if len(canonical(g,[0]*n))==n:
            return g

def trial(g,cap,repeats=1,audit=False,noise=0,seed=0,mode='single',budget=400000,trace=None,block=False,revisit=False):
    rng=random.Random(seed)
    agent=explore(cap,repeats,audit,revisit)
    here=0
    marks=set()
    op=next(agent)
    reads=moves=0
    previous_read=False
    for t in range(1,budget+1):
        bit=0
        if op==4:
            if mode!='absent':
                marks.add(here)
            if mode=='mirror':
                marks.add(here+len(g)//2)
        elif op==5:
            reads+=1
            if not block or not previous_read:
                flip=rng.random()<noise
            bit=int((here in marks) != flip)
        else:
            moves+=1
            here=g[here][op]
        previous_read=(op==5)
        if trace is not None:
            trace.append((t,op,bit,here))
        try:
            op=agent.send(bit)
        except StopIteration as e:
            m=e.value
            truth=tuple(row for _,row in canonical(g,[0]*len(g)))
            return ('abstain' if m is None else 'correct' if m==truth else 'wrong',t,reads,moves,len(m or ()))
    return ('budget',budget,reads,moves,0)

def batch():
    raw=[['n','run','cap','noise','repeats','audit','mode','budget','result','steps','reads','moves','estimate']]
    agg=[['n','trials','cap','noise','repeats','audit','mode','budget','correct','wrong','abstain','exhausted','median_steps']]
    def run(n,count,cap,noise=0,reps=1,audit=False,mode='single',budget=400000):
        costs=[]
        counts=Counter()
        for i in range(count):
            seed=100000*n+i
            g=draw(n,random.Random(seed))
            if mode in ['mirror','cover']:
                # Connected double cover, domain A is a cycle, B repeats on both sheets.
                a=tuple(range(1,n))+(0,)
                b=tuple(list(range(1,n//2))+[0])
                # B reversed within each half
                b=tuple((j//(n//2))*(n//2)+b.index(j%(n//2)) for j in range(n))
                g=graph(a,b)
            out=trial(g,cap,reps,audit,noise,seed+99000000,mode,budget)
            raw.append([n,i,cap,noise,reps,int(audit),mode,budget,*out])
            counts[out[0]]+=1
            costs.append(out[1])
        agg.append([n,count,cap,noise,reps,int(audit),mode,budget,
                    *[counts[k] for k in ('correct','wrong','abstain','budget')],statistics.median(costs)])
    for n in [4,8,12,16,24,32]:
        run(n,60,32)
    for noise in [0.01,0.05,0.10]:
        for reps,audit in [(1,False),(1,True),(5,False),(5,True),(11,True),(21,True)]:
            run(12,200,16,noise,reps,audit)
    for limit in [1000,2500,5000,10000]:
        run(12,200,16,.05,11,True,budget=limit)
    run(12,60,8)
    run(12,60,16,mode='absent')
    for n in [6,8,12,16,24,32]:
        for mode in ['cover','mirror']:
            run(n,1,32,0,1,True,mode)
    save('trials',raw)
    save('summary',agg)
    log=[['step','command','reply','true_site_evaluator_only']]
    print(trial(draw(8,random.Random(800000)),12,trace=log))
    save('trace',log)
if __name__=='__main__':
    exact()
    batch()
