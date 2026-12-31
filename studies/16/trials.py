"""Path-level spot checks. The analytic conclusions do not rely on Monte Carlo."""
from fractions import Fraction as F
import random
from pathlib import Path
from classify import save


def walk(r,a,b,num,den,n):
    # Explicit multigraph. Every button wire has weight den, every terminal wire num.
    hub=[]
    for door,parts in enumerate([a,b]):
        for count in parts:
            neighbours=[None]*(count*den)+[door]*num
            hub.extend([neighbours]*count)
    hits=steps=0
    for _ in range(n):
        while True:
            dest=r.choice(r.choice(hub))
            steps+=2
            if dest is not None:
                hits+=dest==0
                break
    return hits,steps


def persistent(r,n):
    # One trajectory. Both arms use the permanent colours on the same six lamps.
    heads=[0]*4
    choices=0
    for index in range(-300,n):
        bits=[]
        for room,f in enumerate([(0,1,2,3,4,5),(0,)*6]):
            field=[1,1,1,0,0,0]
            r.shuffle(field)    # permutation of the wiring, preserves the marked sites
            seq=list(f)
            r.shuffle(seq)
            for i,contacts in enumerate([seq,[seq[0]]*6]):
                j=2*room+i
                if r.getrandbits(1):
                    heads[j]=r.getrandbits(1)
                for k in contacts:
                    heads[j]|=field[k]
            v,h=heads[2*room:2*room+2]
            bits.append(v if v!=h else r.getrandbits(1))
        if index>=0:
            choices+=bits[0] if bits[0]!=bits[1] else r.getrandbits(1)
    return choices


def main():
    seeds=list(map(int,Path('seeds.txt').read_text().split()))
    n=200000
    cases=[((1,1),(2,),1,1),((6,)*3+(1,)*9,(9,)+(2,)*9,1,1),
           ((7,1,1,1,1),(3,3,3,2),1,1),((7,1,1,1,1),(3,3,3,2),4,11)]
    rows=[]
    for seed,(a,b,num,den) in zip(seeds[1:],cases):
        hits,steps=walk(random.Random(seed),a,b,num,den,n)
        rows.append(dict(test='walk',seed=seed,q=sum(a),z=F(num,den),trials=n,A=hits,steps=steps))
    count=persistent(random.Random(seeds[5]),n)
    rows.append(dict(test='persistent',seed=seeds[5],q=6,z='',trials=n,A=count,steps=''))
    save('trials',rows)


if __name__=="__main__":
    main()
