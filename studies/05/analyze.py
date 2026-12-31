import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.stats import binomtest
import json
from pathlib import Path
params=json.loads(Path('draw.json').read_text())
assert params['extra_test']=='faulty_memory'
on=params['change']
def decode(st):
    return [tuple(int(c,16) for c in st[j:j+3]) for j in range(0,len(st),3)]
def clock(st):
    d=decode(st)
    horizon=0
    for q in range(4):
        s=0;seen={};t=0;last=0
        while (q,s) not in seen:
            seen[q,s]=t
            m,a,b=d[s]
            x=q//2
            if m!=x:last=t+1
            q=q%2*2+(1-x)
            s=b if m>=2 and x else a
            t+=1
        if last>seen[q,s]:return -1
        horizon=max(last,horizon)
    return horizon
def oracle(p,h=256):
    # one interleaved channel, reset measurement timing; a perfect probe strictly pays at first encounter
    r=1-2*p/100
    v=[0.]
    for j in range(1,(h+1)//2+1):
        v.append(max(v[j-k]+.5*k+.5*sum(r**a for a in range(k))-.2 for k in range(1,j+1)))
    return (v[h//2]+v[(h+1)//2])/h
def evaluate(f):
    n=len(f);wid=48
    digits=np.array([decode(g.ljust(36,'0')) for g in f.dna],int)
    m,a,b=digits.transpose(2,0,1).reshape(3,-1).repeat(4,axis=1)
    w=np.arange(n*wid)%4
    x=w//2; q=m>=2
    offset=(np.arange(n*wid)//wid)*wid
    init=np.zeros(n*wid);init.reshape(n,wid)[:,:4]=.25
    def operator(p,tempo=False,fake=False):
        rows=[];cols=[];weights=[]
        acc=np.zeros_like(init)
        for read in ([np.zeros_like(x),np.ones_like(x)] if fake else [x]):
            out=np.where(q,((np.maximum(0,m-2))>>read)%2,m)
            factor=.5 if fake else 1.
            acc+=factor*(out==x)
            policy=offset+4*np.where(q&(read==1),b,a)
            for e,prob in [(0,1-p*.01),(1,p*.01)]:
                if prob==0:continue
                world=3-w if tempo else 2*(w%2)+((1-x)^e)
                rows.append(policy+world);cols.append(np.arange(n*wid));weights.append(np.full(n*wid,prob*factor))
        T=csr_matrix((np.concatenate(weights),(np.concatenate(rows),np.concatenate(cols))),shape=(n*wid,n*wid))
        assert np.allclose(T.sum(axis=0),1)
        return T,acc
    def sim(u,h,p=0,tempo=False,fake=False):
        T,acc=operator(p,tempo,fake)
        tot=np.zeros_like(init)
        for _ in range(h):
            tot+=u;u=T@u
        assert np.max(abs(u.reshape(n,wid).sum(1)-1))<2e-12
        def avg(z):return (tot*z).reshape(n,wid).sum(1)/h
        hit=avg(acc);rate=avg(q)
        return u,hit-.2*rate,hit,rate
    def add(key,out):
        for k,r in zip(('net','acc','rate'),out[1:]):f[key+'_'+k]=r
    for p in (0,params['mystery_p'],5,12,50):
        test=sim(init,256,p)
        add('p'+str(p),test)
        limit=oracle(p)
        assert np.max(test[1])<=limit+1e-10
        idx=f.p==p
        if idx.any():
            train=sim(init,64,p)[1]
            assert np.max(abs(train[idx]-f.loc[idx,'fitness1e8']/1e8))<5.001e-9
            for key,vals in zip(('net','acc','rate'),test[1:]):f.loc[idx,key]=vals[idx]
            f.loc[idx,'gap']=limit-test[1][idx]
    add('fake',sim(init,256,0,False,True))
    assert np.max(abs(f.fake_acc-.5))<1e-12
    u=sim(init,on)[0]
    add('base',sim(u,64))
    v=np.zeros_like(u).reshape(n,12,4);v[:,0]=u.reshape(n,12,4).sum(axis=1)
    add('reset',sim(v.ravel(),64))
    add('invert',sim(u.reshape(n,12,4)[:,:,::-1].flatten(),64))
    # at onset advance one extra step, then run at double speed
    y=u.reshape(n,12,4)[:,:,[2,0,3,1]].flatten()
    add('fast',sim(y,64,tempo=True))
    return f
def main():
    hist=pd.read_csv('history.csv',dtype={'dna':str,'seed':str})
    assert len(hist)==14400 and hist.seed.nunique()==960
    f=hist[hist.generation==120].copy().reset_index(drop=True)
    f['lock']=f.dna.map(clock)
    f['clock']=f.lock.between(0,8)
    f=evaluate(f)
    f.to_csv('results.csv',index=False,float_format='%.12f')
    tab=f.groupby(['p','S','method']).agg(hits=('clock','sum'),total=('clock','size'),net=('net','mean'),acc=('acc','mean'),rate=('rate','mean'),gap=('gap','mean'),test2=('p2_net','mean'),stable=('base_net','mean'),fault=('reset_net','mean'),jump=('invert_net','mean'),speed=('fast_net','mean'),fake=('fake_net','mean'))
    tab.to_csv('summary.csv',float_format='%.10f')
    print(tab.round(4).to_string())
    sub=f[(f.S==12)&(f.p==0)].pivot(index='rep',columns='method',values='clock')
    a=int((sub.evo&~sub.random).sum());b=int((sub.random&~sub.evo).sum())
    print('primary',a,b,binomtest(a,a+b).pvalue if a+b else 1)
    for k in ['evo','random']:print(k,binomtest(int(sub[k].sum()),48).proportion_ci())
    print('optima',[(p,oracle(p)) for p in (0,2,5,12,50)])
if __name__=='__main__':main()
