"""Finite directed graph modulo simultaneous renaming. Sorted slots retain multiplicities."""
from basics import *
def contact(z):
    r,s=z['r'],z['s'];t=[w.index(1)for w in z['signals']]
    return [[t[duration(r,s,d,10)[t.index(i)]] for i in I]for d in range(1,6)]
E=list(combinations(range(4),2))
def edges(x,k,f):
    a=tuple(j//5 for j in x);b=tuple(j%5 for j in x)
    rev=[5*v+u for u,v in zip(a,b)]
    for i,j in E:
        for d in (1,2):
            if a[i]==a[j]:
                yield tuple(sorted(rev)),0,0
                continue
            w=i if a[i]<a[j]else j
            u=f[d][a[w]];v=b[w] if k==0 else f[d if k==1 else 3-d][b[w]]
            y=rev.copy();y[w]=5*v+u
            def drop(c,new):return int(len(set(c))==4 and c[w]==min(c) and new>max(c))
            yield tuple(sorted(y)),drop(a,u),drop(b,v)
def components(adj,back):
    # Iterative two-pass SCC decomposition
    seen=set();order=[]
    for i in range(len(adj)):
        if i in seen:continue
        stack=[(i,0)];seen.add(i)
        while stack:
            x,j=stack[-1]
            if j<len(adj[x]):
                y=adj[x][j];stack[-1]=x,j+1
                if y not in seen:seen.add(y);stack.append((y,0))
            else:order.append(x);stack.pop()
    owner={};parts=[]
    for x in reversed(order):
        if x in owner:continue
        p=[x];owner[x]=len(parts)
        for v in p:
            for y in back[v]:
                if y not in owner:owner[y]=len(parts);p.append(y)
        parts.append(p)
    return [p for p in parts if all(owner[v]==owner[t] for v in p for t in adj[v])]
def reverse(idx,back):
    d={i:0 for i in idx};q=list(d)
    for i in q:
        for j in back[i]:
            if j not in d:d[j]=d[i]+1;q.append(j)
    return d
def graph(k,seed,f):
    init=(0,0,0,5*f[seed][0])
    xs=[init];ids={init:0};adj=[];flips=[];back=defaultdict(list)
    for i,x in enumerate(xs):
        a=[];z=[]
        for y,b,c in edges(x,k,f):
            if y not in ids:ids[y]=len(xs);xs.append(y)
            a.append(ids[y]);z.append(b+2*c);back[ids[y]].append(i)
        adj.append(a);flips.append(z)
    quiet=[i for i,x in enumerate(xs)if len(set(x))==1]
    d=reverse(quiet,back);a=components(adj,back)
    assert sum(all(len(set(xs[i]))==1 for i in p)for p in a)<=len(quiet)
    c=reverse([i for p in a for i in p],back)
    groups=Counter((len(p),int(any(len(set(xs[i]))>1 for i in p)),int(any(any(b&1 for b in flips[i]) for i in p)),int(any(any(b&2 for b in flips[i]) for i in p)))for p in a)
    row=dict(link=k,phase=seed+1,states=len(xs),quiet=len(quiet),toQuiet=len(d),radius=max(d.values(),default=-1),fromStart=d.get(0,-1),closed=len(a),terminalRadius=max(c.values()),activeComponent=sum(n for (sz,l,b,w),n in groups.items()if l),changingComponent=sum(n for (sz,l,b,w),n in groups.items()if b),flipStates=sum(any(b&1 for b in z) for z in flips))
    print(row,'SCCs',groups,flush=True)
    return row,xs,adj,flips,d
def single(f,phases,seed):
    starts=[tuple(sorted([0]*3+[f[c][0]]))for c in seed]
    pool=list(set(starts));hit=set(pool);drop=False
    for a in pool:
        for i,j in E:
            if a[i]==a[j]:continue
            for d in phases:
                y=tuple(sorted(a[:i]+(f[d][a[i]],)+a[i+1:]))
                assert y[-1]>=a[-1]
                if i==0 and len(set(a))==4 and f[d][a[i]]>a[-1]:drop=True
                if y not in hit:pool.append(y);hit.add(y)
    return len(hit),drop
def main():
    f=contact(load('timer'));out=[]
    for k,i in product(range(3),(1,2)):
        row,*_=graph(k,i,f);out.append(row)
    write('classes',out)
    rows=[]
    for z in read('timers'):
        if z['swap']!='1' or z['strong']!='1':continue
        r,s=decode(z['r']),decode(z['s']);g=dict(r=r,s=s,signals=__import__('race').words(r));m=contact(g)
        for size in (2,5):
            allowed=(1,2) if size==2 else tuple(I)
            n,b=single(m,allowed,allowed)
            rows.append(dict(rule=z['s'],phases=size,states=n,canDrop=int(b)))
    print(rows);write('single',rows)
if __name__=='__main__':main()
