"""Detailed controls and intervention tests of A. No trained function of state is used."""
from model import *
def controls(f):
    F,resp,allowed,good=solve(f=f)
    def advance(z,d):
        for _ in range(d):z=F[z]
        return z
    seeds=range(4096);W=Counter(advance(z,32) for z in seeds)
    G=sorted(W.keys()&good)
    def anysite(z):return any(rot(z,i,12) in good for i in range(12))
    global_new=[z for z in seeds if not anysite(z) and anysite(advance(z,32))]
    native=Counter();phase=Counter()
    tests=Counter();tot=Counter()
    branch=set();pairs=[];Z=set()
    for x in G:
        native[bits(x)[-2]+bits(x)[2]+str(advance(x,8)&1)]+=W[x]
        for a,b in product([0,1],repeat=2):
            z=advance(paint(x,a,b),8);branch.add((x,a,b,z))
            tail,cyc=loop(z,lambda u:F[u]);Z.update(tail+cyc)
            phase[(len(tail),len(cyc))]+=W[x]
        for d in (8,9):
            zz=[advance(paint(x,a,b),d) for a,b in product([0,1],repeat=2)]
            for ab,z in enumerate(zz):
                for i,u in enumerate(zz):pairs.append((z,u,divmod(i,2),W[x]))
                a,b=divmod(ab,2)
                for q,v in enumerate([a,b]):
                    def rec(label,success):
                        tests[label]+=W[x]*int(success);tot[label]+=W[x]
                    y=advance(put(z,0,q),3)
                    assert (y&1)==v
                    rec('same_visible',((z>>(10 if q==0 else 2))&1)==v)
                    rec('full_rewrite_after',y in good)
                    rec('full_rewrite_before',z in good)
                    for q2,v2 in enumerate([a,b]):
                        rec('repeat_query',resp[advance(y,8)][q2]==v2)
                    for c in [0,1,2]:
                        i,j=(c,c) if c!=2 else (x>>10&1,x>>2&1)
                        rec(f'erase_before_{c}',resp[paint(z,i,j)][q]==v)
                        zz1=advance(paint(F[paint(x,a,b)],i,j),d-1)
                        rec(f'erase_after1_{c}',resp[zz1][q]==v)
                    for j in range(-5,7):
                        rec(f'flip_{j}',resp[z^(1<<(j%12))][q]==v)
                    rec('wrong_query',resp[z][q^1]==v)
    cells=(-3,-2,-1,1,2,3)
    trans=[]
    for h in range(7):
        for sites in combinations(cells,h):
            mask=sum(1<<(j%12) for j in sites)
            value=sum(w*sum(i==j for i,j in zip(resp[(z&~mask)|(u&mask)],answers)) for z,u,answers,w in pairs)
            n=sum(2*w for z,u,answers,w in pairs)
            trans.append(dict(mask=mask,sites=' '.join(map(str,sites)),size=h,ok=value,total=n,all_pairs=all(resp[(u&mask)|(v&~mask)]==resp[u] for v in Z for u in Z)))
    write(f'transplant{f}.csv',trans)
    # True repetition uses the entire response-preserving class, not only the observed Z.
    R=set().union(*allowed)
    while True:
        valid={z for z in R if F[z] in R and all((z2:=advance(advance(put(z,0,q),3),8)) in R and resp[z2]==resp[z] for q in (0,1))}
        if valid==R:break
        R=valid
    ready=[x for x in G if all(z in R for xx,a,b,z in branch if x==xx)]
    # Can any good starting state accept indefinitely many complete new writes after a read?
    Rw=good.copy();depth=[]
    while True:
        valid={x for x in Rw if all(advance(put(z,0,q),3) in Rw for a,b in product([0,1],repeat=2) for z in sum(loop(advance(paint(x,a,b),8),lambda u:F[u]),[]) for q in (0,1))}
        depth.append([len(valid),sum(W[x] for x in valid)])
        if valid==Rw:break
        Rw=valid
    return dict(rule=f,initial=len(good),warm=sum(W[x] for x in G),unique=G,new=sum(1 for x in seeds if x not in good and advance(x,32) in good),global_new=global_new,native=dict(native),cycles={str(k):v for k,v in phase.items()},states=len(Z),tests={k:[tests[k],tot[k]] for k in tests},minimal=[next(t for t in trans if t['all_pairs'])],repeated_perfect=ready,rewrite_depth=depth)
if __name__=='__main__':
    save('memory.json',[controls(f) for f in (70,199)])
