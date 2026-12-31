"""Cross-check selected circuits against physical worlds, including all forced histories."""
from itertools import product,combinations
from common import F,read,save,step,bit

def controller(name,history):
    # The first listed passing local instruction for each world. Ranks are an explicit witness.
    typ='independent' if name=='shared' else name
    rank=([0,1,3,4,5,8,2,6,7]if typ=='faithful'else[0,1,2,3,5,6,4,7,8])
    a,r=(17733,128) if typ=='faithful'else(18156,160)
    qs,m=history
    if name=='shared' and m==3:return ('park',0)
    i=max(range(len(qs)),key=lambda i:rank[qs[i]])
    d=a//(3**qs[i])%3
    return (i,d) if d!=2 else ('park',bit(r,qs[i]))

def advance(state,c,d,r):
    qs,m=state
    a=list(qs)
    # The local witness writes relative Y into a cell addressed by relative U.
    p=3**d;a[c]+=p*(r+1-(a[c]//p)%3)
    # Monitor. Track consistency between motor and command across colours.
    s=d^r
    m=[[1,2],[1,3],[3,2],[3,3]][m][s]
    return (tuple(a),m)

def run(n,name):
    allbits=list(product((0,1),repeat=n))
    worlds=[(0,b)for b in allbits]
    if name=='faithful':worlds+=[(1,(0,)*n)]
    elif name=='shared':worlds+=[(1,(r,)*n)for r in range(2)]
    else:worlds+=[(1,b)for b in allbits]
    events=list(product(range(n),range(2),range(2)))
    runs={j:sum(1<<i for i,(h,b) in enumerate(worlds)if h==j) for j in [0,1]}
    eventsets={(c,d,r):sum(1<<i for i,(h,b) in enumerate(worlds)if
                  ((d if h else 0)^b[c])==r) for c,d,r in events}
    def status(w):
        return -1 if not w else 1 if not (w&runs[0]) else 0 if not (w&runs[1]) else 2
    init=(runs[0]|runs[1],((0,)*n,0))
    todo=[init]
    seen={init}
    sig={}
    done=0;edges=0;missed=0
    while todo:
        w,state=todo.pop()
        cmd=controller(name,state)
        if status(w)!=2:
            done+=1
            assert cmd==('park',status(w))
            if name=='shared'and controller('independent',state)[0]!='park':missed+=1
            continue
        assert cmd[0]!='park'
        sig[w]=tuple(status(w & eventsets[v])for v in events)
        if w!=init[0]:
            assert all(status(w&eventsets[cmd+(b,)])!=2 for b in (0,1)),(n,name,w,state,cmd,[worlds[i]for i in range(len(worlds))if w>>i&1])
        for e in events:
            subset=w & eventsets[e]
            if not subset:continue
            edges+=1
            item=(subset,advance(state,*e))
            if item not in seen:
                todo.append(item);seen.add(item)
    for s,t in combinations(sig.values(),2):
        assert any(p>=0 and q>=0 and p!=q for p,q in zip(s,t))
    assert len(sig)==dict(independent=5**n,faithful=3**n,shared=2*3**n-1)[name]
    if name=='shared' and n>1:assert missed>0
    return dict(model=name,colours=n,worlds=len(worlds),nonterminal=len(sig),
                minimum_states=len(sig)+2,witness_configurations=len(seen),
                edges=edges,terminal_configurations=done,monitor_only=missed)

def main():
    save('worlds',[run(n,name)for n in range(1,5)
                  for name in ['independent','faithful','shared']])
    print('All reachable prefixes through four colours checked in three worlds.')

if __name__=='__main__':main()
