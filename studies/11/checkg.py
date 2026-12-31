"""Independent scalar replay of every strict location, including alternate controls."""
from free import counts, reverse,local,trajectory
from model import *
import numpy as np
B=(0,1)
def words(s):return list(map(int,s.split()))
def strans(F,x):
    bits=[(x>>i)&1 for i in range(len(F))]
    return sum(local(f,bits[i-1],bits[i],bits[(i+1)%len(F)])<<i for i,f in enumerate(F))
def majority(F):
    return [((a&b)|(b&c)|(a&c)) for i,b in enumerate(F) for a,c in [(F[i-1],F[(i+1)%len(F)])]]
def align(f,x,p,d):
    ix=[(p+(j-1)*d)%len(f) for j in range(len(f))]
    return [f[k] if d==1 else reverse(f[k]) for k in ix],sum((x>>k&1)<<j for j,k in enumerate(ix))
def openworld(r):
    f=words(r['initial_rules']);x=int(r['initial'])
    p=int(r['site']);d=int(r['direction']);T=int(r['settle'])
    assert not any(f[i] in (105,150) and f[(i+j)%24]==150 for i in range(24) for j in (1,-1))
    assert int(150 in f)==int(r['initial_has150'])
    history=[]
    for i in range(T+1):
        history.append(dict(rules=f,z=x))
        if i<T:
            assert f!=majority(f)
            x,f=strans(f,x),majority(f)
    assert f==majority(f)==words(r['final_rules']) and x==int(r['settled'])
    assert f[p] in (105,150) and f[(p+d)%24]==150
    tail,C=loop(x,lambda z:strans(f,z))
    assert int(r['transient'])==len(tail) and C[0]==int(r['entry'])
    rule,initial=align(f,x,p,d)
    C=[align(f,z,p,d)[1] for z in C]
    values=counts(C)
    for k in values.keys()&r.keys():assert values[k]==int(r[k]),(k,values[k],r[k])
    assert values['strict']
    return history,rule,C
def measures(C,F):
    n=len(C)
    X=np.array(C,dtype=np.int64)
    Q=X&1;Y=(X>>3)&1;U=(np.roll(X,-1)>>1)&1
    A=np.roll(Q,1);B1=np.roll(Y,1)
    assert np.array_equal(U,Q^A^B1)
    def best(T,*cols):
        key=sum(x<<j for j,x in enumerate(cols));cc=np.bincount(key*2+T,minlength=2**(len(cols)+1))
        return int(cc.reshape((-1,2)).max(axis=1).sum())
    def besttwo(T,z):return max(best(T,*k) for k in combinations(z,2))
    ans={}
    fields=[Q,A,B1,np.roll(Y,2)]
    y1=np.roll(Y,-1);y2=np.roll(Y,-2)
    ans['strong_base']=besttwo(Y,fields)
    ans['strong']=int((Y==U).sum()>ans['strong_base'])
    ans['future_hits']=int((y2==U).sum())
    ans['future_base']=besttwo(y2,fields+[Y])
    ans['future_rich']=besttwo(y2,fields+[Y,y1])
    ans['future_strong']=int(ans['future_hits']>ans['future_base'])
    ans['future_more']=int(ans['future_hits']>ans['future_rich'])
    ans['random_phase_hits_num']=int(sum((Q^np.roll(A^B1,k)==Y).sum() for k in range(n)))
    ans['both_earlier']=best(Y,A,B1)
    # Flipping u(t+1) cannot influence y(t+2) two sites away. Rejoin the same history
    # after each test. A flip to u(t) reverses the estimate of y(t) without changing y(t).
    ans['flip_memory_hit']=sum((strans(F,z^2)>>1&1)==(z>>3&1) for z in C)
    ans['writes_back']=sum((strans(F,z^2)^strans(F,z))&1 for z in C)
    ans['later_reach']=sum(((strans(F,strans(F,z^2))^strans(F,strans(F,z)))>>3)&1 for z in C)
    assert all((strans(F,z^2)^strans(F,z))&8==0 for z in C)
    return ans
def main():
    out=[];samples=[];extensions=[]
    for i in [0,1]:
        a=rows(f'born{i}.csv')
        totals={k:int(v) for k,v in rows(f'formation{i}.csv')[0].items()}
        assert len(a)==totals['strict_locations']
        assert len(set((r['batch'],r['trial']) for r in a))==totals['strict_worlds']
        # independent signal seeds evaluated at each selected location. Matched across
        # locations in the same world by index via the world-specific stream.
        for j,r in enumerate(a):
            H,F,C=openworld(r);q=measures(C,F);n=len(C)
            assert q['random_phase_hits_num']==counts(C)['shift_num']
            assert q['flip_memory_hit']==n-int(r['correct'])
            key=[i,int(r['batch']),int(r['trial']),int(r['site']),int(r['direction'])]
            seeds=np.random.default_rng([391140762,11,*key[:3]]).integers(0,2**24,64)
            wins=0;ok8=0;extra=0
            for z in seeds:
                x=int(z)
                for section in H[:-1]:x=strans(section['rules'],x)
                _,x=align(H[-1]['rules'],x,key[3],key[4])
                _,cyc=trajectory(F,x)
                if len(cyc)<8:continue
                more=counts(cyc);wins+=more['strict'];ok8+=more['support']==8
                if more['strict']:extra+=int(more['correct']>more['yy'])
            q.update(dict(new64=wins,all8_64=ok8,also_yy64=extra))
            out.append(dict(stream=i,batch=key[1],trial=key[2],site=key[3],direction=key[4],period=n,correct=int(r['correct']),**q))
            if key[:3]==[0,361,2194] or q['future_more'] or (i==1 and j==0):
                samples.append(dict(key=key,r=r,checks=q,history=H,rules=F,cycle=C))
    write('extra.csv',out)
    save('examples.json',samples)
    for i in (0,1):
        a=[r for r in out if r['stream']==i]
        print(i,[(k,sum(r[k] for r in a)) for k in ['strong','future_strong','future_more','new64','all8_64','also_yy64']],sum(r['new64']>0 for r in a),sum(r['new64']==64 for r in a))
    for e in samples[:3]:print(e['key'],e['checks'])
if __name__=='__main__':main()
