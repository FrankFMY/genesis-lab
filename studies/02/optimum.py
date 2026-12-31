"""Exact minimax binary decision under a single bad return bit."""
from functools import lru_cache
from maplab import maps,make_word,parity,save

YES=[sum(1<<s for s in range(16) if parity(q&s)) for q in range(16)]
def solve(costs,depth=6):
    @lru_cache(None)
    def dp(clean,used,k):
        alive=clean|used
        if not (alive&1 and alive&65534):return (0,0)
        if k==0 or (clean&1 and clean&65534 and k<3):return (10**6,0)
        best=(10**6,0)
        for q in range(1,16):
            if costs[q]>=best[0]:continue
            worst=0
            for match in (~YES[q],YES[q]):
                c=clean&match
                u=(used&match)|(clean&~match)
                val=dp(c,u,k-1)[0]
                worst=max(worst,costs[q]+val)
                if worst>=best[0]:break
            if worst<best[0]:best=(worst,q)
        return best
    v=dp(65535,0,depth)[0]
    # verify, also serialize reachable strategy for both possible outcomes
    tree={}
    def emit(c,u,k):
        key=f'{c}/{u}/{k}'
        if key in tree:return key
        q=dp(c,u,k)[1]
        if q:
            tree[key]=[q]+[emit(c&m,(u&m)|(c&~m),k-1) for m in (~YES[q],YES[q])]
        else:
            assert not((c|u)&1 and (c|u)&65534)
            tree[key]=[0,int(bool((c|u)&65534))]
        return key
    root=emit(65535,0,depth)
    worst=0
    for s in range(16):
        for fault in range(-1,depth):
            key=root
            total=0
            for t in range(depth+1):
                q,*vtx=tree[key]
                if not q:
                    assert vtx[0]==int(bool(s))
                    worst=max(total,worst)
                    break
                key=vtx[parity(q&s)^(fault==t)]
                total+=costs[q]
    assert v==worst
    dp.cache_clear()
    return v,tree
if __name__=='__main__':
    import json
    cache={}
    rows=[['map','moves','max_reads','tree_nodes']]
    trees={}
    for i,(_,loops) in enumerate(maps()):
        cost=tuple(len(make_word(q,loops)) for q in range(16))
        if cost not in cache:cache[cost]=solve(cost)
        val,trees[i]=cache[cost]
        rows.append([i,val,6,len(trees[i])])
    with open('trees.json','w') as f:json.dump(trees,f)
    save('optimum',rows)
    print(rows)
