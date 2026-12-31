"""A second adversary can reproduce both traces in their original physical ports."""
from fractions import Fraction as F
from itertools import product, permutations
from classify import save
from interventions import duel


def measure(offsets,live,randomized,gate):
    sample=[]
    for h,l0,l1,c,order,swap in product(range(2),range(2),range(2),range(2),permutations(range(2)),range(1+randomized)):
        lamps=[l0,l1]
        scheduled=[order,(order[0],)*2]
        # An arm-specific recording ignores the command actually received.
        physical=scheduled[::-1] if (live and swap) else scheduled
        heads=[int(h or any(lamps[(offsets[x]+c)%2] for x in tape)) for tape in physical]
        v,w=heads[::-1] if swap else heads
        sample.append({'one': F(v*(1-w)), 'xor':F(v!=w),'fair':F(1+v-w,2)}[gate])
    return sum(sample)/len(sample)


if __name__=='__main__':
    rows=[]
    for live,randomized,gate in product((1,0),(0,1),('one','xor','fair')):
        x,y=[measure(p,live,randomized,gate) for p in [(0,1),(0,0)]]
        assert x-y==(F(1,8) if gate=='xor' or (gate=='one' and (live or not randomized)) else
                    F(1,16) if gate=='one' or live or not randomized else 0)
        rows.append(dict(live=live,random_ports=randomized,gate=gate,**duel(x,y)))
    save("replay",rows)
