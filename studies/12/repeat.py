"""K. Exhaust all two-fault spacings by detecting the first-fault orbit. Hidden-only toggles."""
from model import *
def check_pair(step):
    x=rot(1630,-1),rot(36224,-1)
    x=history(x,step,32)[-1]; assert shape(x)==14
    phases=history(x,step,20);assert x==phases[-1] and len(set(phases))==20
    @lru_cache(None)
    def safe(u):
        seen=set()
        while u not in seen:
            if shape(u)!=14:return False
            seen.add(u);u=step(u)
        return True
    stats=[];allgaps=[]
    for phase,y in enumerate(phases[:-1]):
        hits=[0]*40
        for first in range(6,15):
            u=perturb(y,1<<first);seen={};masks=[]
            while u not in seen:
                seen[u]=len(masks)
                if shape(u)!=14:
                    masks.append(0);break
                masks.append(sum(int(safe(perturb(u,1<<j)))<<(j-6) for j in range(6,15)))
                u=step(u)
            h=seen[u];p=len(masks)-h
            def mask(i):return masks[i if i<h else h+(i-h)%p]
            every=511
            for i in range(1,len(masks)+1):every&=mask(i)
            for i in range(40):hits[i]+=mask(i+1).bit_count()
            allgaps.append(dict(phase=phase,first=first,tail=h,period=p,always=every.bit_count(),mask=every,failed_first=int(shape(u)!=14),values=' '.join(map(str,masks))))
        stats+=[dict(phase=phase,gap=i+1,forever=x) for i,x in enumerate(hits)]
    return stats,allgaps
def switches(step):
    data=[]
    for r in read('agency.csv'):
        f,g=r['f'],r['g']
        a=r['sa'],r['za'];b=r['sb'],r['zb']
        @lru_cache(None)
        def advance(x):return step(x,f,g,6)
        def hit(x,y):
            seen=set()
            while x not in seen:
                if x==y:return True
                seen.add(x);x=advance(x)
            return False
        def ok(x,y):return {j for j in range(1,64) if hit((x[0],x[1]^j),y)}
        u=ok(a,b);v=ok(b,a);w=u&v
        def depth(a):return min((i.bit_count() for i in a),default=7)
        data.append(dict(f=f,g=g,sa=a[0],za=a[1],sb=b[0],zb=b[1],a2b=depth(u),b2a=depth(v),toggle=depth(w),best=min(w,key=lambda i:(i.bit_count(),i),default=0),total=len(w)))
    return data
if __name__=='__main__':
    import sys
    rule=direct if '--scalar' in sys.argv else go
    st=lru_cache(None)(lambda x:rule(x,42626,58499))
    stats,periods=check_pair(st)
    write('repeated.csv',stats);write('spacings.csv',periods)
    print(sum(r['forever'] for r in stats),len(stats)*81,sum(r['always'] for r in periods),len(periods)*9,stats[0],max(r['period'] for r in periods))
    tests=switches(rule)
    write('switches.csv',tests)
    print(Counter(r['toggle'] for r in tests))
    for cond in [lambda r:min(r['a2b'],r['b2a'])==1,lambda r:max(r['a2b'],r['b2a'])==1,lambda r:r['toggle']==1,lambda r:r['toggle']<7]:
        t=[r for r in tests if cond(r)];print(len(t),len(set((r['f'],r['g']) for r in t)),t[:1])
    print([r for r in tests if r['f']==5476 and r['g']==22901])
