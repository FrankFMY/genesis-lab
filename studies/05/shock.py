"""One persistent inversion, initially calibrated automaton. Independent of training code."""
from fractions import Fraction as F
import pandas as pd
import numpy as np
from itertools import product
from pathlib import Path
import json
H=256
Q=F(1,100)
C=F(1,5)
def bound(S,H=H,q=Q):
    # DP with an interval cap S. t=0 means no probe yet. Gains in units 1/(5*b*H).
    assert 0<=q<=F(1,2)
    a,b=q.numerator,q.denominator
    best=[0]*(H+1);when=[()]*(H+1)
    for t in range(H-1,-1,-1):
        for j in range(1,min(H-t,S)+1):
            gain=5*a*j*(H+1-t-j)-(b*H-a*t)+best[t+j]
            if gain>best[t]:
                best[t]=gain;when[t]=(t+j,)+when[t+j]
    return q*F(H+1,2)-F(best[0],5*b*H),when[0]
def schedule(checks,H=H,q=Q):
    cost=(1-q)*C*len(checks)
    for jump in range(1,H+1):
        test=next((i+1 for i,t in enumerate(checks) if t>=jump),0)
        cost+=q/H*(C*(test or len(checks))+(checks[test-1] if test else H+1)-jump)
    return cost
def decode(st):
    return [int(c,16) for c in st]
def runs(m):
    return [x for j in range(m) for x in (0,2*(j+1) if j+1<m else 1)]
def exact(g,H=H):
    # counts over all 2^H bit strings, including aggregate age, NOT Monte Carlo
    n=len(g)//2
    P=[1]+[0]*(n-1);A=[0]*n
    ages=checks=0
    for _ in range(H):
        N=[0]*n;B=[0]*n
        ages*=2;checks*=2
        for i in range(n):
            for v in g[2*i:2*i+2]:
                k=v//2
                N[k]+=P[i]
                if v%2:checks+=P[i]
                else:B[k]+=A[i]+P[i]
        ages+=sum(B)
        P,A=N,B
    assert sum(P)==2**H
    return F(checks,2**H),F(ages,H*2**H)
def direct(g,H=H,one=.5,repeat=None):
    # independent evaluation: propagate probability of undetected shock for q=1
    n=len(g)//2
    m=np.zeros((n,2));m[0,:]=.5
    e=np.zeros_like(m)
    checks=err=0.
    for t in range(H):
        e+=m/H
        a=np.zeros_like(m);b=np.zeros_like(e)
        for i in range(n):
            for j in range(2):
                v=g[2*i+j]
                p1=.5 if repeat is not None else one
                p0=(p1 if j else 1-p1)
                if repeat is None:
                    w=(m[i,0]+m[i,1])*p0
                    z=(e[i,0]+e[i,1])*p0
                else:
                    w=m[i,j]*repeat+m[i,1-j]*(1-repeat)
                    z=e[i,j]*repeat+e[i,1-j]*(1-repeat)
                a[v//2,j]+=w
                if v%2:checks+=w
                else:b[v//2,j]+=z
        err+=b.sum()
        m,e=a,b
    return checks,err
def loss(g,**args):
    a,b=direct(g,**args)
    return .2*a+.01*b
def main():
    data=[]
    for s in list(range(1,101))+[128,H]:
        c,t=bound(s)
        assert schedule(t)==c
        data.append((s,float(c),str(c),' '.join(map(str,t))))
    pd.DataFrame(data,columns=['S','loss_lower','exact','schedule']).to_csv('bounds.csv',index=False)
    threshold=bound(24)[0]
    print('det bound',threshold,'unrestricted',bound(H))
    print('four-state biased',float(H*C/128+Q/H*sum((H+1-j)*F(127,128)**j for j in range(1,H+1))))
    w=pd.read_csv('gates.csv',dtype={'gate':str,'seed':str})
    assert w.seed.nunique()==64 and len(w)==1920
    raw=w[w.generation==120].to_dict('records')
    for j in range(1,9):
        raw.append(dict(rep=j,method='run',gate=''.join(format(t,'x') for t in runs(j)),q=1))
    for row in raw:
        g=decode(row['gate'])
        a,b=exact(g)
        assert np.allclose([float(a),float(b)],direct(g),rtol=0,atol=2e-10)
        value=a*C+Q*b
        if row['method']!='run':
            assert abs(float(C*a+Q*b*row['q'])-row['cost1e10']/1e10)<5.2e-11
        row.update(checks=float(a),miss_if_flip=float(b),loss0=float(C*a),loss1=float(value),loss2=float(C*a+2*Q*b),beats24=int(value<threshold),beats_none=int(value<F(257,200)),bias40=loss(g,one=.4),bias60=loss(g,one=.6),correlated=loss(g,repeat=.75))
    df=pd.DataFrame(raw);df.to_csv('gate_results.csv',index=False,float_format='%.12f')
    print(df.groupby(['q','method']).agg({'checks':'mean','loss0':'mean','loss1':['min','mean','median','max'],'loss2':'mean','beats24':'sum','beats_none':'sum','bias40':'mean','bias60':'mean','correlated':'mean'}).round(6).to_string())
    print(df[df.method=='run'].round(6).to_string(index=False))
    print(df[(df.method=='evo')&(df.q==1)].sort_values('loss1').head().to_string(index=False))
    print('threshold',float(threshold))
    pairs=df[df.q.eq(1)&df.method.ne('run')].pivot(index='rep',columns='method',values='beats24')
    print(pd.crosstab(pairs['evo'],pairs['random']))
if __name__=='__main__':main()
