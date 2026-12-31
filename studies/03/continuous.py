"""Exploratory one trajectory, no resets. Candidate output depends on <=D last inputs."""
from extra import db,save,root
import random,statistics
from collections import Counter
def packed(seq,d):
    w=0
    for i,b in enumerate(seq):
        w=((w<<1)|b)&((1<<d)-1)
        if i>=d-1:yield w
def cycle(d,rng):
    seq=db(d)
    j=rng.randrange(len(seq))
    flip=rng.randrange(2)
    a=tuple(b^flip for b in seq[j:]+seq[:j])
    return a+a[:d-1]
def fit(seq,values,d):
    table={}
    for x,y in zip(packed(seq,d),values):
        if table.setdefault(x,y)!=y:return None
    if len(table)<2**d:return None
    return tuple(table[i] for i in range(2**d))
def run():
    rng=random.Random(root+33)
    out=[['sample','bound','true_memory','estimated','distinct_random','recovered','order_plus_one_disagreements','discovered_with_longer']]
    for limit in [6,10,14]:
        for idx in range(100):
            seq=cycle(limit,rng)
            xs=list(packed(seq,limit))
            assert len(set(xs))==len(xs)==2**limit
            # Random table with exact chosen minimal suffix depth.
            d=rng.randint(1,limit)
            a=[rng.randrange(2) for _ in range(2**d)]
            a[1<<(d-1)]=1-a[0]
            target=tuple(a*(2**(limit-d)))
            vals=[target[x] for x in xs]
            table=fit(seq,vals,limit)
            assert table==target
            found=next(k for k in range(limit+1) if table==table[:2**k]*(2**(limit-k)))
            assert found==d
            rnd=len(set(packed((rng.randrange(2) for _ in seq),limit)))
            # D+1 impostor: bit that immediately preceded this D-word during training.
            # Prehistory may be arbitrary; take 0 for the first measured window.
            prev=[0]*len(xs)
            for i,x in enumerate(xs):prev[x]=seq[i-1] if i else 0
            alt=tuple(target[w%len(xs)]^prev[w%len(xs)]^(w>>limit) for w in range(2*len(xs)))
            assert [alt[w] for w in packed((0,)+seq,limit+1)]==vals
            disagree=sum(y!=target[i%len(xs)] for i,y in enumerate(alt))
            assert disagree==len(xs)
            ext=cycle(limit+1,rng)
            long_vals=[alt[x] for x in packed(ext,limit+1)]
            assert fit(ext,long_vals,limit+1)==alt
            assert fit(ext[1:],long_vals,limit) is None
            out.append([idx,limit,d,found,rnd,int(table==target),disagree,1])
    save('continuous',out)
    for d in [6,10,14]:
        s=[r for r in out[1:] if r[1]==d]
        print('continuous',d,len(s),statistics.mean(x[4]/(1<<d) for x in s),sum(x[4]==(1<<d) for x in s))
if __name__=='__main__':run()
