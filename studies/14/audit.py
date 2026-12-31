"""Cross-check without quotienting by outcome names. Use time coordinates."""
from certificate import partition,change,hit,blocks
from basics import *
def graph_full(d):
    # Role exchange every step. Explore every reachable pair of FOUR ordered clocks.
    start=((hit(0,d),0,0,0),(0,)*4)
    seen={start};todo=[start];back=defaultdict(set);drops=0
    sink=set()
    for x,y in todo:
        worst=any(a==b==4 for a,b in zip(x,y))
        if worst:sink.add((x,y))
        dropping=False
        for a,b in combinations(range(4),2):
            for t in (2,3):
                if x[a]==x[b]:node=(y,x)
                else:
                    w=min((a,b),key=x.__getitem__)
                    h=change(x,w,t);g=change(y,w,5-t)
                    flip=len(set(x))==4 and min(x)==x[w] and h[w]>max(x)
                    assert not(worst and flip)
                    dropping|=flip;node=(g,h)
                if worst:assert any(i==j==4 for i,j in zip(*node))
                if node not in seen:seen.add(node);todo.append(node)
                back[node].add((x,y))
        drops+=dropping
    dist={v:0 for v in sink};queue=list(sink)
    for v in queue:
        for u in back[v]:
            if u not in dist:dist[u]=dist[v]+1;queue.append(u)
    assert len(dist)==len(seen)
    return dict(phase=d,states=len(seen),locked=len(sink),dropStates=drops,radius=max(dist.values()),start=dist[start],reduced=len({tuple(sorted(zip(*v)))for v in seen}))
def expand():
    # Independently enumerate all qualifying labelled timer laws directly.
    # Label zero is distinguished by the physical readout.
    laws=[]
    for tail in permutations(I[1:]):
        order=(0,)+tail
        r=[order[(order.index(i)+1)%5]for i in I]
        def rev(x):return order[(order.index(x)-1)%5]
        for s in PERMS:
            a=[rev(rev(s[r[i]])) for i in I]
            if a[0]!=r[0]or a[r[0]]!=0:continue
            b=[rev(a[r[i]])for i in I]
            x=[b[a[i]]for i in I];y=[a[b[i]]for i in I]
            ans=[]
            for i in I:
                z={i}
                for j in range(6):z={f[t]for t in z for f in (x,y)}
                ans.append(len(z))
            if min(ans)!=5:continue
            group={I};g=[I]
            for f in g:
                for t in(x,y):
                    u=tuple(t[j]for j in f)
                    if u not in group:group.add(u);g.append(u)
            if len({s[:2]for s in group})==20:
                laws.append(dict(r=signature(r),s=signature(s),size=len(group)))
    assert len(laws)==48
    write('labelled',laws)
def main():
    write('twoClockProof',partition());expand()
    rows=[graph_full(i) for i in (2,3)];write('independent',rows)
    print(rows)
if __name__=='__main__':main()
