from census import *
C,N=split()
W=C+N
ALL=(1<<len(W))-1
CM=(1<<len(C))-1
parts=[[sum(1<<j for j,w in enumerate(W) if w[a]==r) for r in X] for a in X]
def done(mask,kind):
    return mask.bit_count()<=1 if kind=='id' else not (mask&CM and mask&~CM)
def tree(kind='id'):
    @lru_cache(None)
    def val(m):
        if done(m,kind):return (0,0,-1)
        options=[]
        for a in X:
            sub=[m&b for b in parts[a] if m&b]
            if len(sub)>1:
                child=[val(t) for t in sub]
                options.append((1+max(v[0] for v in child),m.bit_count()+sum(v[1] for v in child),a))
        return min(options)
    return val
def fixed_design(kind):
    for k in range(9):
        ok=[]
        for cols in combinations(X,k):
            keys=[tuple(w[a] for a in cols) for w in W]
            if (len(set(keys))==len(W) if kind=='id' else set(keys[:len(C)]).isdisjoint(keys[len(C):])):ok.append(cols)
        if ok:return k,ok
if __name__=='__main__':
    for k in ['class','id']:
        v=tree(k);print(k,v(ALL),v.cache_info(),fixed_design(k))
