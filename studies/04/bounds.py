from agent import CYCLE,FORMS
from experiment import save
from collections import Counter
import itertools

def prove():
    rows=[['rotation','sign','min_weight','min_distance','effect_i','effect_j']]
    for rot,sign in itertools.product(range(64),range(2)):
        x=0;idx=[]
        for t in range(1,225):
            x=(2*x+(CYCLE[(t+rot)%64]^sign))&63
            if t>=33:idx.append(t%6*64+x)
        code=[0]+[sum(((h>>b)&1)<<i for i,b in enumerate(idx)) for h in FORMS]
        m=min(w.bit_count() for w in code[1:])
        d,i,j=min(((w^z).bit_count(),i,j) for i,w in enumerate(code) for j,z in enumerate(code[:i]))
        rows.append([rot,sign,m,d,i,j])
    save('distance',rows)
    print(Counter((r[2],r[3]) for r in rows[1:]))
if __name__=='__main__':prove()
