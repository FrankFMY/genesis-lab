"""Balanced episodes and counterfactuals, using rational finite distributions."""
from collections import Counter
from itertools import product,combinations
from common import F, M, save

HALF=F(1,2)


def distribution(pairs):
    c=Counter()
    for x,p in pairs:
        if p:c[x]+=p
    assert sum(c.values())==1
    return dict(c)


def inner(a,b):
    return sum(v*b.get(x,0) for x,v in a.items())


def concentration(a):
    return inner(a,a)


def mean_score(a,m=M):
    return (1+(m-1)*concentration(a))/m


def chosen(a,b,m=M,gain=1):
    return HALF+gain*(mean_score(a,m)-mean_score(b,m))/8


def trace(keys,own=True,inv=0,mode='live',p=HALF):
    def events():
        for u,x,r,b in product(range(2),repeat=4):
            w=(p if b else 1-p)/8
            y,z=(u,x) if own else (x,u)
            if mode=='common':
                # x is the natural driver. b is a private flip of its suggestion.
                u=x^b
                y=u if own else x
                z=r
            elif mode=='constant':y=0
            elif mode=='override':y,z=(r,x) if own else (x,r)
            elif mode=='noise':y=y^b
            elif mode=='masked':y=y^r
            y^=inv
            values=dict(u=u,x=x,y=y,z=z,r=r,b=b,v=y)
            yield tuple(values[k] for k in keys),w
    return distribution(events())


def effects():
    a,b=trace('uy'),trace('uy',False)
    rows=[]
    def add(name,x,y,why,coef=1):
        rows.append(dict(test=name,C_A=concentration(x),C_B=concentration(y),
                     gain=coef,p_A=chosen(x,y,gain=coef),interpretation=why))
    for k in ['uy','uz','y','u','yz','uxy','uyz','uxyz']:
        add(k,trace(k),trace(k,False),'change stored fields')
    for mask in range(4):
        add('independent_encodings_'+str(mask),trace('uy',True,mask&1),trace('uy',False,mask>>1),'fixed sign recoding')
    add('cut',a,b,'independent signs or deleted loop',0)
    add('opposed',a,b,'reverse one internal update',-1)
    add('both_negative',a,b,'reverse both internal updates',1)
    add('same_history',b,b,'identically distributed histories')
    add('exchange_memory',b,a,'exchange tag banks before choice')
    add('future_override',a,b,'actuation disabled only after choice')
    add('unplug_next_motor',a,b,'history retained while Y no longer drives emitted action')
    add('override_during_exposure',trace('uy',mode='override'),trace('uy',False,mode='override'),'independent replacement of U')
    add('live_vs_constant',a,trace('uy',mode='constant'),'passive state always zero')
    add('noisy_vs_constant',trace('uy',mode='noise',p=F(1,4)),trace('uy',mode='constant'),'live flips with probability 1/4')
    add('masked_no_context',trace('uy',mode='masked'),trace('uy',False,mode='masked'),'fair mask not stored')
    add('masked_context',trace('uyr',mode='masked'),trace('uyr',False,mode='masked'),'same mask recorded')
    add('false_agency',trace('uy',False,mode='common',p=F(0)),b,'A and B both passive')
    add('live_vs_common',a,trace('uy',False,mode='common',p=F(0)),'same data without interventions')
    add('noisy_vs_common',trace('uy',mode='noise',p=F(1,4)),trace('uy',False,mode='common',p=F(0)),'both outputs balanced')
    save('effects',rows)
    rows=[]
    for m in [1,2,3,4,8,16,32,64]:
        for flips in range(m+1):
            # Self and other exchange tags. Contributions of mixed pairs cancel.
            old=m-flips
            def score(v,w):
                return (m+old*(old-1)*concentration(v)+flips*(flips-1)*concentration(w)
                          +2*old*flips*inner(v,w))/m**2
            x,y=score(a,b),score(b,a)
            rows.append(dict(m=m,new_per_tag=flips,p_old_tag=HALF+(x-y)/8,p_new_tag=HALF+(y-x)/8))
    save('switch',rows)
    rows=[]
    for actions in (2,3,4,8,16,32):
        for m in (1,2,4,8,16,64):
            p=HALF+F((m-1)*(actions-1),8*m*actions*actions)
            rows.append(dict(alphabet=actions,m=m,p_self=p))
    save('sizes',rows)


def cues():
    # The previously learned "manual" tag is assigned to a fresh physical side.
    # This can represent an advance routing notice without a visible path difference.
    p=chosen(trace('uy'),trace('uy',False))
    rows=[]
    for prop in ['original','announced_swap','hidden_swap','scrambled','both_passive','both_live']:
        for left in (0,1):
            # left=1 means the original (A) identity is currently to the left.
            law={'original':[(1,1)],'announced_swap':[(0,0)],'hidden_swap':[(1,0)],
                 'scrambled':[(1,1),(0,1)],'both_passive':[(1,None)],'both_live':[(1,None)]}[prop]
            pl,ps=F(0),F(0)
            for manual,active in law:
                q=p if manual else 1-p
                pl+=q if left else 1-q
                ps+=int(prop=='both_live') if active is None else (q if active else 1-q)
            rows.append(dict(condition=prop,old_A_on_left=left,p_left=pl/len(law),p_has_control=ps/len(law)))
    save("cues",rows)


def challenge():
    rows=[]
    for m in [1,2,4,8,16,32]:
        for j in range(17):
            f=F(j,16)
            a=trace('uy',True,mode='common',p=f)
            b=trace('uy',False,mode='common',p=f)
            q=chosen(a,b,m)
            assert q==HALF+F(m-1,8*m)*f*(1-f)
            rows.append(dict(m=m,flip=f,observed_contrast=2*f*(1-f),
                    p_self=q,optimal_blind_sign=1-(f**m+(1-f)**m)/2))
    save('challenge',rows)
    rows=[]
    for i in range(17):
        for j in range(17):
            e,f=F(i,32),F(j,32)
            x=trace('uy',True,mode='noise',p=e)
            y=trace('uy',False,mode='common',p=f)
            q=chosen(x,y)
            assert (q>HALF)-(q<HALF)==(f>e)-(f<e)
            rows.append(dict(live_error=e,private_flip=f,p_live=q))
    save("conflict",rows)


def sparse():
    # Position labels are withheld from the mechanism. One uniformly drawn
    # subset of coordinates is shared by all stored records on that decision.
    rows=[]
    for word in ('uyz','uyzv','uxyzv','uyzvv','uyzvzz','uyzvz'):
        for k in range(1,len(word)+1):
            ps=[]
            for idx in combinations(range(len(word)),k):
                key=''.join(word[i] for i in idx)
                ps.append(chosen(trace(key),trace(key,False)))
            rows.append(dict(available=word,subset=k,n=len(ps),p_self=sum(ps)/len(ps)))
    save('subsets',rows)


if __name__=='__main__':
    effects()
    cues()
    challenge()
    sparse()
