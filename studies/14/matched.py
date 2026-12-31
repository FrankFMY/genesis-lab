from basics import *
from race import choose,words
from random_order import contact
def code(k):return {0:'=',1:'L',-1:'R'}[k]
def event(i,w,W=10):
    return [c for b in w for j in ((2,3)if b=='p'else(3,2))for c in pulse(i,j,W)]
def build(n,patterns,W=10):
    pre=sum([pulse(i,2,W)for i in range(n)],[])
    return pre+sum([event(i,w,W)for i,w in enumerate(patterns)],[])+pre
def windows(x,k):
    return Counter(tuple(x[i:i+k])for i in range(len(x)-k+1))
def equal(x,y,K):
    assert x[:K]==y[:K] and x[-K:]==y[-K:]
    assert all(windows(x,k)==windows(y,k) for k in range(1,K+1))
def position(z):
    if 't'in z:return [4-k for k in ranks(z['t'])]
    return [w.index(1)for w in z['signals']]
def ballot0(t,h):return ''.join(code((t[h[i]]<t[h[j]])-(t[h[i]]>t[h[j]]))for i,j in combinations(range(len(h)),2))
def levels(z):
    fns=[z['p'],z['q']]
    pairs=list(permutations(I,2));m=[]
    for source in pairs:
        seen={source:0};line=[source]
        for x,y in line:
            for f in fns:
                g=f[x],f[y]
                if g not in seen:seen[g]=1+seen[x,y];line.append(g)
        assert len(seen)==20
        m.append(max(seen.values()))
    return max(m)
def balanced(name):
    z=load(name);r,s=z['r'],z['s'];t=position(z);W=10 if name=='timer'else 12
    inputs=list(''.join(v)for v in product('pq',repeat=6));outputs=defaultdict(list);rows=[]
    for x in inputs:
        j=run((0,),build(1,[x],W),r,s)[0]
        assert j==seq(z['u'],*[z[c]for c in x],z['u'])[0]
        outputs[j].append(x);rows.append(dict(word=x,label=j,position=t[j]))
    write(name+'Codes',rows)
    hist=Counter();union=Counter();states=[]
    for h in product(I,repeat=4):
        weight=math.prod(len(outputs[i])for i in h)
        a=[outputs[i][0]for i in h]
        assert run((0,)*4,build(4,a,W),r,s)==h
        ranks0=tuple(t[i] for i in h)
        ballot=ballot0(t,h)
        hist[len(set(h))]+=weight
        union[ballot]+=weight
        states.append(dict(labels=signature(h),times=signature(ranks0),responses=ballot,weight=weight,words=' '.join(a)))
    write(name+'States',states)
    assert sum(hist.values())==64**4 and len(union)==75
    top=[x for x in states if len(set(x['times']))==4 and '4'not in x['times']]
    assert len(top)==24
    return dict(width=W,total=sum(hist.values()),byDistinct=dict(hist),strict=hist[4],strictClasses=len([v for v in union if '='not in v]),exposed=sum(v['weight']for v in top),allResponses=len(union),diameter=levels(z),counts=[len(outputs[i])for i in I])
def prefix(z,j):
    r,s=z['r'],z['s']
    a='p'*(3+5*j)+'q'+'p'*(3+5*j)
    b='p'*(4+5*j)+'q'+'p'*(2+5*j)
    x,y=event(0,a),event(0,b)
    runs=lambda x:[i for i,v in enumerate(x)if v==0]
    gaps=lambda x:Counter(t-u for t,u in zip(runs(x)[1:],runs(x)[:-1]))
    assert gaps(x)==gaps(y) and Counter(x)==Counter(y)
    K=40+100*j
    equal(x,y,min(K,50))
    if j>0:assert x[:K]==y[:K]and x[-K:]==y[-K:] and windows(x,K)==windows(y,K)
    t=position(z)
    def now(word):
        h=run((0,2,4,3),word,r,s)
        return signature(h),signature(t[k] for k in h)
    aa,va=now(x);bb,vb=now(y)
    return dict(j=j,length=len(x),pcount=a.count('p'),qcount=1,k=K,a=aa,b=bb,timesA=va,timesB=vb)
def extras():
    z=load('timer');t=position(z);out=[]
    for j in (0,1,2,5,10):
        row=prefix(z,j);assert row['timesA']=='0123'and row['timesB']=='4123';out.append(row)
    write('windows',out)
    other=[]
    for v in read('timers'):
        if v['swap']==v['strong']=='1':
            r=decode(v['r']);s=decode(v['s']);w=dict(r=r,s=s,signals=words(r))
            x=prefix(w,0)
            other.append(dict(rule=v['s'],A=x['timesA'][0],B=x['timesB'][0]))
    write('other',other)
    # Sensitivity to shifting one real encounter by one tick, preserving all other events.
    r,s=z['r'],z['s'];rows=[]
    for label,pat in enumerate(['pppqppp','ppppqpp']):
        a=event(0,pat)
        for i,k in enumerate(a):
            if k!=0:continue
            for delta in (-1,1):
                b=a[:];b[i]=-1;assert b[i+delta]==-1;b[i+delta]=0
                state=run((0,),b,r,s)[0]
                rows.append(dict(word=label,tick=i+1,delta=delta,time=t[state],same=int(t[state]==4*label)))
    write('jitter',rows)
    print('windows',out[0],other,Counter((d['word'],d['time'])for d in rows))
    # Search for strictly opposite choices after identical current complete preference orders.
    u=read('timerStates')
    for x,y in combinations(u,2):
        if '='in x['responses']or x['responses']!=y['responses']: continue
        a,b=decode(x['labels']),decode(y['labels'])
        for i in range(4):
            for word in ('p','q'):
                left,right=[run(h,event(i,word),r,s)for h in (a,b)]
                for v,w in combinations(range(4),2):
                    if {choose(r,h,v,w)for h in (left,right)}=={v,w}:
                        res=dict(left=x,right=y,i=i,word=word,before=[x['times'],y['times']],after=[signature(t[e]for e in h)for h in (left,right)],menu=[v,w])
                        dump('twins',res);print(res);return
    raise AssertionError
def main():
    a={w:balanced(w)for w in ('witness','timer')};print(a);dump('balanced',a)
    extras()
if __name__=='__main__':main()
