"""Exploratory composition: paid calibration + first evolved clock + gate + response rules."""
from analyze import decode
from shock import decode as gate_decode,exact,bound
from patterns import recover
import pandas as pd
import numpy as np
from scipy.sparse import csr_matrix
from fractions import Fraction as F
def step(w):
    return 2*(w%2)+1-w//2
def shift(w,j):
    for _ in range(j):w=step(w)
    return w
def get_parts():
    f=pd.read_csv('results.csv',dtype={'dna':str})
    clk=decode(f[(f.method=='evo')&(f.S==12)&(f.rep==0)&(f.p==0)].iloc[0].dna)
    g=pd.read_csv('gate_results.csv',dtype={'gate':str})
    gate=gate_decode(g[(g.method=='evo')&(g.q==1)&(g.rep==6)].iloc[0].gate)
    assert recover(gate)=='001100'
    return clk,gate
def combine(clk,gate,rule,H=256,q=.01,delta=2,mask=15):
    # Seven used states in original clock, initial 3 transition states plus four phase states.
    # Gate runs only in phase states. On recalibration it returns to 0.
    init={0,clk[0][1],clk[0][2]}
    assert len(init)==3 and all(clk[s][0]==4 for s in init)
    locked={}
    for w in range(4):
        s=0
        for _ in range(2):
            s=clk[s][1+w//2];w=step(w)
        locked[w]=s
    assert len(set(locked.values()))==4
    for w,s in locked.items():assert clk[s][0]==w//2 and clk[s][1]==locked[step(w)]
    keys=[(s,0) for s in sorted(init)]+[(s,j) for s in sorted(locked.values()) for j in range(6)]
    assert len(set(keys))==27
    index={k:i for i,k in enumerate(keys)}
    # Joint state has physical phase, controller state. T is regular step and J changes phase before a step.
    rows=[];cols=[];weights=[]
    size=len(keys)*4
    price=np.zeros(size);miss=np.zeros(size);jump=np.zeros(size,int)
    for k,(s,g) in enumerate(keys):
        for w in range(4):
            i=k*4+w;x=w//2;jump[i]=k*4+shift(w,delta)
            for bit in (0,1):
                m,a,b=clk[s]
                dest=a
                nxt=0
                if s in init:
                    price[i]+=.5
                    dest=clk[s][1+x]
                else:
                    pred=next(v for v in locked if locked[v]==s)
                    z=gate[g*2+bit] if (1<<pred)&mask else 2*g
                    nxt=z//2
                    if z%2 and rule!='none':
                        price[i]+=.5
                        if x!=m:
                            if rule=='invert':
                                predicted=next(v for v in locked if locked[v]==s)
                                dest=locked[step(3-predicted)]
                            elif rule=='restart':dest=0;nxt=0
                            elif rule=='reuse':dest=clk[0][1+x];nxt=0
                            elif rule!='ignore':raise ValueError(rule)
                    else:miss[i]+=.5*(x!=m)
                rows.append(index[dest,nxt]*4+step(w));cols.append(i);weights.append(.5)
    T=csr_matrix((weights,(rows,cols)),shape=(size,size))
    v=np.zeros(size);v[index[0,0]*4:index[0,0]*4+4]=.25
    assert len(set(jump))==size
    checks=err=0.
    for _ in range(2):
        checks+=price@v;err+=miss@v;v=T@v
    assert checks==2 and err==0
    # v = no-jump distribution, b = mass after jump conditional on some jump in H
    b=np.zeros(size)
    for t in range(1,H+1):
        pushed=np.empty(size);pushed[jump]=v
        b+=pushed/H
        u=(1-q*t/H)*v+q*b
        assert abs(u.sum()-1)<1e-10
        checks+=price@u;err+=miss@u
        v=T@v;b=T@b
    return checks,err,.2*checks+err
def main():
    clk,gate=get_parts()
    rows=[]
    for rule in ['none','ignore','invert','restart','reuse']:
        for delta in [1,2,3]:
            a,b,c=combine(clk,gate,rule,q=1.,delta=delta)
            d,e,f=combine(clk,gate,rule,q=.01,delta=delta)
            z=combine(clk,gate,rule,q=0.,delta=delta)[2]
            assert abs(.99*z+.01*c-f)<1e-8
            rows.append(dict(rule=rule,delta=delta,checks_cond=a,miss_cond=b,no_flip_loss=z,loss_cond=c,loss_mix=f))
    out=pd.DataFrame(rows);out.to_csv('combined.csv',index=False,float_format='%.12f')
    print(out.round(7).to_string(index=False))
    print('equal weights',out.groupby('rule').loss_mix.mean())
    u,v=exact(gate)
    assert abs(float(F(2,5)+u/5+v/100)-out[(out.rule=='invert')&(out.delta==2)].loss_mix.item())<1e-9
    print('det bound incl calibration',float(F(2,5)+bound(27)[0]))
if __name__=='__main__':main()
