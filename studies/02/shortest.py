"""Find shortest closed walks in the lifted parity tracker, allowing inverses."""
from maplab import maps,travel,make_word,parity,save
from optimum import solve
from collections import deque
import json

def short(g,l):
    reached=[0]
    tree=set()
    for u in reached:
        for j in range(2):
            v=g[j][u]
            if v not in reached:
                reached.append(v)
                tree.add(2*u+j+1)
    chords=[k for k in range(1,2*len(g[0])+1) if k not in tree]
    todo=deque([(0,0)])
    paths={(0,0):()}
    while todo:
        u,q=todo.popleft()
        for j in range(2):
            for d in (1,-1):
                v=g[j][u] if d==1 else g[j].index(u)
                e=2*(u if d==1 else v)+j+1
                r=q^(1<<chords.index(e) if e in chords else 0)
                if (v,r) not in paths:
                    paths[v,r]=paths[u,q]+(e*d,)
                    todo.append((v,r))
    words=[paths[0,i] for i in range(16)]
    for h in range(64):
        s=sum(travel(g,h,w)<<i for i,w in enumerate(l))
        assert all(travel(g,h,w)==parity(q&s) for q,w in enumerate(words))
    return words

if __name__=='__main__':
    cache={}
    rows=[['map','worst_roundtrip','max_reads','shortest_triplicate','worst_naive6']]
    plans={}
    for i,(g,l) in enumerate(maps()):
        words=short(g,l)
        cost=tuple(2*len(w) for w in words)
        if cost not in cache:cache[cost]=solve(cost)
        val,tree=cache[cost]
        plans[i]=dict(words=words,tree=tree)
        total=sum(cost[1<<j] for j in range(4))
        rows.append([i,val,6,3*total,total+2*cost[15]])
    save('shortest',rows)
    with open('shortest_trees.json','w') as f:json.dump(plans,f)
    print(rows)
