from fractions import Fraction as R
import json,math
from pathlib import Path
import numpy as np
from ports import save
F=R(1,10);abstain=R(1,5);fee=R(1,100)
def e(d):
    return F+(1-2*F)/(1+3**abs(d))
def prob(d):
    return (3**d*3+1)*R(1,4*(3**d+1))
def exact(k):
    err=e(k);samples=R(2*k*(3**k-1),3**k+1)
    return err,samples,err+samples*fee
def cert(c,k):
    # Evaluate the threshold policy forwards from V(0) by Bellman recursion.
    err,avg,_=exact(k)
    V=[err+avg*c,err+avg*c-c]
    for i in range(1,k):
        V.append((V[i]-c-(1-prob(i))*V[i-1])/prob(i))
    assert V[k]==e(k)
    # e(i) is decreasing to F. If e(i) <= F+c, reading cannot improve.
    t=k
    while e(t)>F+c:t+=1
    V+=list(map(e,range(k+1,t+2)))
    assert e(t)<=F+c and e(t)<=abstain
    rows=[]
    for i in range(t+1):
        go=c+prob(i)*V[i+1]+(1-prob(i))*V[abs(i-1)]
        assert V[i]==min(abstain,e(i),go),(i,V[i],go)
        rows.append(dict(price=str(c),d=i,wrong=str(e(i)),read=str(go),abstain=str(abstain),best=str(V[i])))
    return rows
def tail(k,p):
    return sum(math.comb(k,j)*p**j*(1-p)**(k-j) for j in range((k+1)//2,k+1))
def fixed(seed):
    Rg=np.random.default_rng(seed)
    n=100000
    rows=[]
    for k in (1,3,9,31,101):
        H=Rg.integers(0,2,n);S=H^(Rg.random(n)<.1)
        erased=Rg.integers(0,2,n)
        bad=Rg.binomial(k,.25,n)>k//2
        # A fresh birth for every measurement. Error probability per reading 0.30.
        fresh=Rg.binomial(k,.30,n)>k//2
        p=.1+.8*tail(k,.25)
        for label,theory,miss in [('one',p,(S^bad)!=H),('erased',.5,(erased^bad)!=H),('new',tail(k,.3),fresh)]:
            rows.append(dict(k=k,regime=label,trials=n,errors=int(miss.sum()),empirical=miss.mean(),expected=theory))
    return rows
def stopping(seed):
    r=np.random.default_rng(seed)
    n=100000;H=r.integers(0,2,n);S=H^(r.random(n)<.1)
    D=np.zeros(n,dtype=int);T=np.zeros(n,dtype=int);a=np.arange(n)
    while len(a):
        T[a]+=1;D[a]+=2*(S[a]^(r.random(len(a))<.25))-1
        a=a[np.abs(D[a])<3]
    assert np.all(abs(D)==3)
    wrong=(D>0)!=H
    return dict(trials=n,errors=int(wrong.sum()),average_samples=T.mean(),max_samples=int(T.max()),
                average_loss=float(np.mean(wrong+.01*T)))
def main():
    cstar=(abstain-e(3))/exact(3)[1]
    save("bellman.csv",cert(fee,3)+cert(cstar,3))
    rows=[]
    for k in range(1,10):
        err,c,l=exact(k);rows.append(dict(bound=k,err=float(err),steps=float(c),loss=float(l)))
    save("threshold.csv",rows)
    seeds=np.random.SeedSequence(json.load(open("seeds.json"))["memory"]).spawn(2)
    save('origin.csv',fixed(seeds[0]))
    loss=exact(3)[2]
    out=dict(critical=str(cstar),loss=str(loss),maximum_affordable_setup=str(abstain-loss),
             bits=1+.1*math.log2(.1)+.9*math.log2(.9),sim=stopping(seeds[1]))
    Path("stopping.json").write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=="__main__":main()
