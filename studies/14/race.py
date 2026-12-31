from basics import *
from enumerate_laws import level
def words(r):
    h=I;t=[]
    for _ in I:
        t.append([int(x==0)for x in h]);h=seq(h,r)
    return list(zip(*t))
def clocks(r):
    w=words(r)
    return power(r,5)==I and len(set(w))==5 and len({sum(v) for v in w})==1
def choose(r,h,x,y):
    # Every trace is a free-running unit. A coincidence cancels.
    a,b=h[x],h[y]
    for _ in range(5):
        if (a==0)!=(b==0):return x if a==0 else y
        a,b=r[a],r[b]
    return None
def strong(p,q):
    # Works for non-bijective actions as well. Coalesced pairs can never split.
    g={(a,b):{(x[a],x[b])for x in (p,q)if x[a]!=x[b]}for a,b in permutations(I,2)}
    for flip in (False,True):
        y={(0,1)}
        while True:
            z=y|({k for k in g if g[k]&y} if flip else {j for k in y for j in g[k]})
            if len(z)==len(y):break
            y=z
        if len(y)<20:return False
    return True
def info(r,s):
    u,v,p,q=duration(r,s,2,10),duration(r,s,3,10),None,None
    p,q=seq(u,v),seq(v,u)
    width=min(len(level(p,q,x,6))for x in I)
    swap=u[0]==r[0] and u[r[0]]==0
    return dict(r=signature(r),s=signature(s),u=signature(u),v=signature(v),p=signature(p),q=signature(q),rev=int(len(set(s))==5),width=width,swap=int(swap),strong=int(strong(p,q)) if width==5 else 0)
def main():
    any5=list(product(I,repeat=5))
    rs=list(filter(clocks,any5))
    print('quiet clocks',len(rs))
    # With state 0 fixed, relabelling the remaining four nodes gives 24 clocks.
    r=(1,2,3,4,0)
    assert r in rs and len(rs)==24
    rows=[info(r,s)for s in any5];write('timers',rows)
    summary={}
    for b in (-1,0,1):
        a=[z for z in rows if b<0 or z['rev']==b]
        out=dict(clocks=24*len(a),six=24*sum(z['width']==5 for z in a),sixSwap=24*sum(z['width']==5 and z['swap']for z in a),pairs=24*sum(z['strong'] for z in a),both=24*sum(z['strong']and z['swap']for z in a))
        print(b,out);summary[b]=out
    dump('clocks',summary)
    candidates=[z for z in rows if z['strong']and z['swap']]
    if candidates:
        ix=random.Random(SEEDS[1]).randrange(len(candidates)*24)
        z=candidates[ix//24];s=decode(z['s']);perm=(0,)+list(permutations((1,2,3,4)))[ix%24]
        def rel(f):return tuple(perm[f[perm.index(i)]] for i in I)
        d=info(rel(r),rel(s))
        w=dict(index=ix,**{k:decode(d[k])for k in 'rsuvpq'},signals=words(rel(r)))
        assert d['swap'] and d['strong']
        dump('timer',w);print(w)
if __name__=='__main__':main()
