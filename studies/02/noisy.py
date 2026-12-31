"""Fixed train-free candidate policies. All estimates use a working iid likelihood."""
import random,math
from collections import Counter,defaultdict
from maplab import maps,make_word,parity,save,BASE,HAM
COST=[[2*len(make_word(q,l)) for q in range(16)] for g,l in maps()]
YES=[[s for s in range(16) if parity(q&s)] for q in range(16)]
PROTOCOLS=['repeat','code','adaptive','two','diagnose']
MODES=['independent','burst','route','blind_A','clean']
def observer(kind,cost):
    w=[15.]+[1.]*15
    used=Counter()
    bought=False
    unexpected=False
    for t in range(12):
        if kind=='repeat':q=BASE[t//3]
        elif kind=='code':q=(HAM+[14,3,5,9,15])[t]
        elif t<4:q=BASE[t]
        else:
            def utility(q):
                v=sum(w[i] for i in YES[q])
                return v*(sum(w)-v)/((1+.35*used[q])*(1+cost[q]/12))
            q=max(range(1,16),key=utility)
        if kind=='diagnose' and t==6:
            # test a second sensor if the first gives no evidence of a second sheet,
            # or if any of its joint predictions has been contradicted.
            bought=unexpected or w[0]>=max(w[1:])
        channel=int((kind=='two' and t%2==1) or bought)
        y=yield q,channel
        if t>=4 and y!=parity(q&max(range(16),key=w.__getitem__)):unexpected=True
        used[q]+=1
        for s in range(16):
            if parity(q&s)!=y:w[s]/=9
    return sum(w[1:])/sum(w)

def run(seed,kind,shift=False,record=False,controller=None):
    rng=random.Random(seed)
    mid=rng.randrange(26)
    s=rng.choice([0,rng.randrange(1,16)])
    mode='mirror' if shift else rng.choice(MODES)
    noise=[[rng.random()<.08 for j in range(32)] for c in range(2)]
    agent=(controller or observer)(kind,COST[mid])
    q,c=next(agent)
    t=moves=0
    two=False
    trace=[]
    while True:
        y=parity(s&q)
        if mode=='mirror' or (mode=='blind_A' and c==0):y=0
        elif mode!='clean':
            index={'independent':t,'burst':t//4,'route':q,'blind_A':t}[mode]
            y^=noise[c][index]
        moves+=COST[mid][q]
        two|=bool(c)
        if record:trace.append((q,c,int(y)))
        t+=1
        try:q,c=agent.send(int(y))
        except StopIteration as e:
            return seed,mid,s,mode,kind,e.value,moves+12*int(two),int(two),trace

def main():
    raw=[['phase','seed','map','s','mode','policy','score','moves_including_purchase','buy','set']]
    summ=[['phase','policy','mode','n','threshold','exact_point','missed_double','false_double','set_miss','ambiguous','empty','wrong_singleton','mean_moves','bought']]
    for pol in PROTOCOLS:
        def err(p,s):return (1-p if s else p)
        cal=[run(i,pol) for i in range(100000,102000)]
        threshold=sorted(err(x[5],x[2]) for x in cal)[math.ceil(.95*2001)-1]
        for phase,start,num in [('cal',100000,2000),('test',200000,4000),('shift',300000,2000)]:
            groups=defaultdict(Counter)
            for i in range(start,start+num):
                _,m,s,mode,_,p,cost,buy,_=cal[i-start] if phase=='cal' else run(i,pol,phase=='shift')
                pred=int(p>.5)
                good=pred==bool(s)
                ans=''.join(str(j) for j in range(2) if err(p,j)<=threshold)
                raw.append([phase,i,m,s,mode,pol,p,cost,buy,'S'+ans])
                for name in (mode,'all'):
                    a=groups[name]
                    a.update(n=1,ok=int(good),fn=int(not good and s!=0),fp=int(not good and s==0),
                             miss=int(str(int(bool(s))) not in ans),amb=int(len(ans)==2),empty=int(not ans),
                             wrong=int(len(ans)==1 and ans!=str(int(bool(s)))),cost=cost,buy=buy)
            for name,a in groups.items():
                summ.append([phase,pol,name,a['n'],threshold,a['ok'],a['fn'],a['fp'],a['miss'],a['amb'],
                             a['empty'],a['wrong'],a['cost']/a['n'],a['buy']])
    save('noisy',raw)
    save('summary',summ)
if __name__=='__main__':main()
