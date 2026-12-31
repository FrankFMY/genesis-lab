"""Observational equivalence and paid deviations. Analytic resource envelope."""
from pathlib import Path
from math import comb
from fractions import Fraction as R
import json
import numpy as np
from forage import draw, seed, replay, save, S

def slope(m,h):
    use=sum(R(m,3)**d for d in range(1,min(6,h)+1))/6
    read=sum(d*R(m,3)**d for d in range(1,min(6,h)+1))/12
    return 7*use,R(m,2)+read
def tail(k,err=R(1,10)):
    return sum(comb(k,i)*err**i*(1-err)**(k-i) for i in range((k+1)//2,k+1))
def main():
    rows=[]
    for m in [1,2,3]:
        for h in [2,4,6]:
            b,c=slope(m,h)
            rows.append(dict(colours=m,cap=h,benefit=str(b),charge=str(c),zero=str(b/c),
                         net_advantage1=float(b-c),net_advantage4=float(b-4*c)))
    save("envelope.csv",rows)
    B,C=slope(3,6)
    for r in rows:
        a,c=R(r['benefit']),R(r['charge'])
        assert a<=B and a-(B/C)*c<=0
    w=draw(S,1,6,np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[1]))
    pred=replay(w,777)["guess"];assert np.array_equal(pred,w["food"])
    regimes=[]
    for flip in [0,1]:
        act=pred^flip
        side_S=w["food"]
        side_C=act
        regimes.append(dict(flipped=flip,count=len(pred),different=int(np.sum(side_S!=side_C)),
                    success_S=int(np.sum(side_S==act)),success_C=int(np.sum(side_C==act))))
    save("policies.csv",regimes)
    rng=np.random.default_rng(int(Path("probe_seed").read_text()))
    n=100000;truth=rng.integers(0,2,size=n,dtype=np.int8)
    noise=(rng.random((n,9))<.1).astype(np.int8)
    # Under a forced disagreement, recorded side XOR base is 1 iff
    # the world copies the choice, up to the recording error.
    records=truth[:,None]^noise
    tests=[]
    for k in (1,3,5,7,9):
        decision=(records[:,:k].sum(1)>k//2)
        err=int(np.sum(decision!=truth))
        tests.append(dict(k=k,prior=.5,unperturbed_error=.5,theory=float(tail(k)),
                         simulations=n,errors=err,empirical=err/n))
    save("noise.csv",tests)
    eps=next(r["k"] for r in tests if r["theory"]<.01)
    print("first odd number below 1% at 10% noise",eps)
    print("critical price",B/C)
    # Both policies prepay the entire first season. No savings until season two.
    save("value.csv",[dict(seasons=h,copy_prior=.5,delta_if_static=-20,
                  delta_if_copy=39*(h-1),expected=(39*(h-1)-20)/2,
                  min_copy_prior=20/(20+39*(h-1))) for h in [1,2,3,8,16]])
if __name__=="__main__":main()
