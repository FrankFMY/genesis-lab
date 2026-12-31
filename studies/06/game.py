"""Lugano game. Least significant bit = A. Exported strings show ABC."""
from decision import *
from pathlib import Path
from fractions import Fraction as F
import random,csv
from scipy.stats import binom
def abc(i):return ''.join(str(bit(i,j)) for j in R)
def num(st):return int(st[::-1],2)
T=tuple(target(i) for i in X)
SUP=(1,2,4)
def rotate(i):return (i*2)%8+i//4
def causal(x,first):
    # If first A, use A=0. When a=0, run B then C; when a=1, C then B.
    a,b,c=(bit(x,(first+k)%3) for k in R)
    if a==0:
        second=0
        third=b
    else:
        third=0
        second=1-c
    return (second<<((first+1)%3)) + (third<<((first+2)%3))
def first_bound(subset,w=T):
    # match full target wherever the first party can be correct
    return max(sum(bit(w[x],i)==bit(g,bit(x,i)) for x in subset) for i in R for g in range(4))
def classically_attainable(subset,w=T):
    # Recursive dynamic optimization. Later parties see full previous inputs.
    @lru_cache(None)
    def opt(s,rem):
        if not s or not rem:return len(s)
        vals=[]
        for i in rem:
            others=tuple(k for k in rem if k!=i)
            vals.append(sum(max(opt(tuple(x for x in s if bit(x,i)==a and bit(w[x],i)==y),others) for y in (0,1)) for a in (0,1)))
        return max(vals)
    return opt(tuple(subset),(0,1,2))
def H2(e):
    return sum(-x*math.log2(x) for x in (e,1-e) if x>0)
def info(e):return math.log2(3)-H2(e)-(1-e)
def leakage(d):
    # symmetric channel. lambda excludes one address; predict using first observer that loses there.
    joint={(i,k):(d if k==i else (1-d)/2)/3 for i in R for k in R}
    mi=sum(v*math.log2(9*v) for v in joint.values() if v>0)
    score=sum(v*(causal(1<<i,(k+1)%3)==target(1<<i)) for (i,k),v in joint.items())
    assert abs(score-(1-d))<1e-12 and abs(mi-info(d))<1e-12
    return score,mi
def public_tape(n,rng):
    # A perfectly isolated three-setting source is a model assumption.
    return [rng.randrange(3) for _ in range(n)]
def main():
    conf=json.loads(Path('draw.json').read_text())
    assert T in N
    orbit={tuple(u^T[x^v] for x in X) for u in X for v in X}
    assert orbit==set(N)
    stats=[]
    for l in range(1,9):
        scores=co.Counter()
        for sub in combinations(X,l):
            wins=classically_attainable(sub)
            assert first_bound(sub)==wins
            scores[wins]+=1
            stats.append((' '.join(map(abc,sub)),l,wins,wins/l))
        print(l,scores)
    assert classically_attainable(SUP)==2
    assert all([x for x in SUP if causal(x,(k+1)%3)!=T[x]]==[1<<k] for k in R)
    assert all(sum(causal(x,k)==T[x] for x in X)==6 for k in R)
    with open('supports.csv','w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['addresses','size','max_correct','causal_rate']);wr.writerows(stats)
    with open('leak.csv','w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['error','success','bits'])
        for d in [0,.001,.01,.025,.05,.1,.15,.2,.25,1/3]:
            score,mi=leakage(d);wr.writerow([d,score,mi]);print(d,score,mi)
    # Analytic binomial benchmark incl. ideal device, bit noise, spoof and uncorrelated control
    n=120
    alpha=.001
    cut=next(k for k in range(n+1) if binom.sf(k-1,n,2/3)<=alpha)
    noise=conf['noise']
    print('cut',cut,'false alarm max',binom.sf(cut-1,n,2/3),'prev',binom.sf(cut-2,n,2/3))
    rng=random.Random(int(Path('gameseed').read_text()))
    score=co.Counter()
    with open('game_trials.csv','w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['round','setting','target','ordinary','leaked','noisy','selected','lambda_avoided'])
        for t,i in enumerate(public_tape(n,rng)):
            a=1<<i;targetbits=T[a]
            k=rng.choice([z for z in R if z!=i])
            mimic=causal(a,(k+1)%3)
            assert mimic==targetbits
            usual=causal(a,0)
            faulty=targetbits^sum((rng.random()<noise)<<j for j in R)
            wr.writerow([t+1,abc(a),abc(targetbits),abc(usual),abc(mimic),abc(faulty),int(usual==targetbits),abc(1<<k)])
            score['target']+=1;score['ordinary']+=usual==targetbits;score['leaked']+=mimic==targetbits;score['noisy']+=faulty==targetbits
    print(score)
    data={'cut':cut,'n':n,'alpha':alpha,'pnull':float(binom.sf(cut-1,n,2/3)),'power_noise':float(binom.sf(cut-1,n,(1-noise)**3)),'scores':dict(score),'naive_p':{k:float(binom.sf(v-1,n,2/3)) for k,v in score.items()}}
    Path('game.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':main()
