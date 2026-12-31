"""Exhaustive bounded and recursive tests, counting free mask choices symbolically."""
from common import save,F
from itertools import product
from collections import Counter

def follow(p,b):
    return b if p in (2,b) else 2

def match(graph,k,depth=None,tape=None):
    seen={0:0}
    pending=[(0,0)]
    while pending:
        state,level=pending.pop(0)
        if level==depth:continue
        for t in ((0,1) if tape is None else [int(tape[level])]):
            successor=graph[2*state+t]
            asked=follow(seen[state],t)
            if successor in seen and seen[successor]!=asked:return 0,{}
            if successor not in seen or tape is not None:
                pending.append((successor,level+1))
            seen[successor]=asked
    return 4**(k-len(seen)),seen

def count():
    for k in range(1,5):
        c=Counter()
        for g in product(range(k),repeat=2*k):
            for d in range(k+1):
                n,_=match(g,k,d)
                c['depth'+str(d)]+=n
                if not n:break
            c['one_script']+=match(g,k,5,'00111')[0]
            n,seen=match(g,k)
            c['recursive']+=n
            if n:
                c['reached'+str(len(seen))]+=n
                # One physical D erases source, two D states can encode it.
                left={g[2*j+1]for j,p in seen.items()if p==0}
                right={g[2*j]for j,p in seen.items()if p==1}
                c['distinct_D_origins']+=int(left.isdisjoint(right))*n
        assert c['recursive']==c['depth'+str(k)]
        for label in ['one_script']+['depth'+str(d)for d in range(k+1)]+[
                'recursive','reached3','reached4','distinct_D_origins']:
            yield dict(k=k,test=label,matches=c[label],total=4**k*k**(2*k))

def windows():
    for m in range(1,16):
        many=bad=0
        for w in product((0,1),repeat=m):
            states=[0,1,2]
            for t in w:states=[follow(p,t) for p in states]
            freq=Counter(states)
            many+=len(freq)>1
            bad+=3-max(freq.values())
        assert many==bad==2
        yield dict(m=m,ambiguous=many,words=2**m,min_error=F(bad,3*2**m),
                   first='00'+('01'*m)[:m],second='11'+('01'*m)[:m])

if __name__=='__main__':
    save('census',count())
    save('windows',windows())

if __name__=='__main__':
    from certificate import total,connected
    save('general',[dict(k=k,all_reached=connected(k),passes=total(k),
                         tables=(4*k*k)**k) for k in range(1,21)])
