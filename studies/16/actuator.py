"""Exploratory actor substitution. Exact laws from the intentions and actual presses."""
from collections import Counter
from itertools import product, permutations
from fractions import Fraction as F
from interventions import duel
from classify import save


def final_channel(f,enabled):
    # Fixed coin for each comparison. Uniform intentions and independent overrides.
    d=[]
    for coin in (0,1):
        outcomes={}
        for intent in (0,1):
            outcomes[intent]=[(coin+f[intent if enabled else other])%2 for other in (0,1)]
        assert Counter(outcomes[0]+outcomes[1])==Counter((coin+i)%2 for i in f for _ in range(2))
        d.append(1+int(set(outcomes[0]).isdisjoint(outcomes[1])))
    assert d[0]==d[1]
    return d[0]


def probe(f,mode,gate):
    freq=Counter()
    for coin,h,m0,m1,order,noise in product(range(2),range(2),range(2),range(2),
                                             permutations(range(2)),product(range(2),repeat=4)):
        taps={'manual':(order,order[:1]*2),'common':(noise[:2],noise[:2]),
              'separate':(noise[:2],noise[2:])}[mode]
        v,w=[int(h or any((m0,m1)[(coin+f[i])%2] for i in contacts))for contacts in taps]
        freq[(v,w)]+=1
    return sum(k*(F(v*(1-w)) if gate=='one' else F(1+v-w,2))for (v,w),k in freq.items())/sum(freq.values())


if __name__=='__main__':
    rows=[]
    for manual,mode in [(1,'manual'),(0,'manual'),(0,'common'),(0,'separate')]:
        for g in ['one','fair']:
            rooms=[(0,1),(0,0)]
            d,e=[final_channel(f,manual)for f in rooms]
            x,y=[probe(f,mode,g)for f in rooms]
            assert d==1+manual and e==1
            if mode=='common' or mode=='separate' and g=='fair':assert x==y
            if mode=='separate' and g=='one':assert x-y==F(3,64)
            rows.append(dict(manual_at_use=manual,probe=mode,gate=g,menuA=d,menuB=e,**duel(x,y)))
    save('actuator',rows)
