"""Finite processes observed through a restricted set of ports."""
import itertools as it,functools as ft, csv,json,math,collections as co
from pathlib import Path
import numpy as np
def save(f,rows):
    with open(f,'w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def gen(n=3):
    m=1<<n
    edges=[(x,x^(1<<i),1<<i) for i in range(n) for x in range(m) if not x&(1<<i)]
    for p in range(1<<len(edges)):
        g=[0]*m
        for j,(x,y,b) in enumerate(edges):
            if p>>j&1:g[x]|=b;g[y]|=b
        if all((x^y)&~(g[x]^g[y]) for x in range(m) for y in range(x)):yield tuple(g)
def first(g):
    return any(len({v>>i&1 for v in g})==1 for i in range(len(g).bit_length()-1))
def query(g,mu,a,external=0):
    # outputs x on controlled ports are clamped to a; the rest copy (or invert)
    vals=[g[x]&mu for x in range(len(g)) if x&mu==a and not ((x^g[x]^external)&~mu)]
    assert len(vals)==1
    return vals[0]
def settings(n,pool):
    return [(mu,a) for mu in pool for a in range(1<<n) if (a&mu)==a]
def classify(T,y,indices):
    buckets=co.defaultdict(list)
    for i,r in enumerate(T):
        buckets[tuple(r[j] for j in indices)].append(i)
    p=co.Counter();mistakes=0;info=0
    for v in buckets.values():
        u=sum(y[i] for i in v);a=len(v)-u
        if u and a:p['mixed']+=1;p['unclear_C']+=a;p['unclear_N']+=u
        else:p['pure_N' if u else 'pure_C']+=len(v)
        mistakes+=min(u,a)
        for k in (u,a):
            if k:info-=k/len(y)*math.log2(k/len(v))
    return dict(classes=len(buckets),mixed=p['mixed'],only_C=p['pure_C'],only_N=p['pure_N'],C_mixed=p['unclear_C'],N_mixed=p['unclear_N'],err=mistakes,conditional_bits=info),buckets
def minimal(T,y):
    # Disagreement mask of every cross-category pair.
    m=len(T[0]);full=(1<<m)-1
    neg=np.array([r for r,z in zip(T,y) if not z]);pos=np.array([r for r,z in zip(T,y) if z])
    weights=(1<<np.arange(m,dtype=np.int64))
    pairs=set(int(z) for z in np.unique((pos[:,None,:]!=neg[None,:,:])@weights))
    if 0 in pairs:return None
    basis=[]
    for p in sorted(pairs,key=int.bit_count):
        if not any((p&a)==a for a in basis):basis.append(p)
    for j in range(1,m+1):
        solutions=[]
        for S in it.combinations(range(m),j):
            k=sum(1<<i for i in S)
            if all(p&k for p in basis):solutions.append(S)
        if solutions:return dict(size=j,total=len(solutions),sample=solutions[0])
def adaptive(T,y):
    n=len(T);allset=(1<<n)-1;pos=sum(1<<i for i,x in enumerate(y) if x)
    acts=[]
    for col in zip(*T):
        partition=co.defaultdict(int)
        for i,k in enumerate(col):partition[k]|=1<<i
        acts.append(tuple(sorted(partition.values())))
    acts=list(dict.fromkeys(acts))
    @ft.lru_cache(None)
    def possible(s,d):
        k=pos&s
        if not k or k==s:return True
        if d==0:return False
        for act in acts:
            groups=[a&s for a in act if a&s]
            if len(groups)>1 and all(possible(a,d-1) for a in groups):return True
        return False
    for d in range(1,9):
        if possible(allset,d):return d
def main():
    G=list(gen());y=[int(not first(g)) for g in G];assert len(G)==744 and sum(y)==64
    designs={'A':[1],'any_one':[1,2,4],'AB':[3],'AB_AC':[3,5],'any_pair':[3,5,6],'all':[7],'any_size':[1,2,3,4,5,6,7]}
    rows=[];minima={};info={}
    for name,pool in designs.items():
        Q=settings(3,pool)
        table=[tuple(query(g,mu,a) for mu,a in Q) for g in G]
        v,buckets=classify(table,y,range(len(Q)));rows.append(dict(design=name,queries=len(Q),**v))
        if v['mixed']==0:
            sol=minimal(table,y);sol['questions']=[Q[i] for i in sol['sample']]
            sol['adaptive']=adaptive(table,y);minima[name]=sol
        else:
            for r,group in buckets.items():
                C=[i for i in group if not y[i]];N=[i for i in group if y[i]]
                if C and N:
                    info[name]=dict(C=G[C[0]],N=G[N[0]],Q=Q,results=r);break
        print(rows[-1],minima.get(name,''),flush=True)
    save('ports.csv',rows)
    Path('port_examples.json').write_text(json.dumps(dict(examples=info,minimum=minima),indent=2)+'\n')
    Q=settings(3,[3,5,6])
    save('processes.csv',[dict(id=i,law=''.join(map(str,g)),no_first=k,answers=''.join(str(query(g,m,a)) for m,a in Q)) for i,(g,k) in enumerate(zip(G,y))])
if __name__=="__main__":main()
