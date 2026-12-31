"""One-bit return observations on two-sheeted covers of labelled graphs."""
from itertools import permutations, product
from collections import Counter
import csv

def save(name,rows):
    with open(name+'.csv','w',newline='') as f:csv.writer(f).writerows(rows)
def parity(n):
    return n.bit_count()&1

def maps(n=3):
    for a,b in product(permutations(range(n)),repeat=2):
        paths={0:()}
        tree=set()
        queue=[0]
        for x in queue:
            for j,y in enumerate((a[x],b[x])):
                if y not in paths:
                    paths[y]=paths[x]+(2*x+j+1,)
                    tree.add(2*x+j+1)
                    queue.append(y)
        if len(paths)!=n:continue
        loops=[]
        for i in range(2*n):
            if i+1 not in tree:
                u,j=divmod(i,2)
                v=(a,b)[j][u]
                loops.append(paths[u]+(i+1,)+tuple(-k for k in reversed(paths[v])))
        yield (a,b),loops

def make_word(q,loops):
    return tuple(e for j,w in enumerate(loops) if q>>j&1 for e in w)

def travel(g,flips,word,mirror=False):
    pos=sheet=0
    for e in word:
        k=abs(e)-1
        u,j=divmod(k,2)
        v=g[j][u]
        if e<0:u,v=v,u
        assert pos==u
        pos=v
        sheet^=flips>>k&1
    assert pos==0
    return 0 if mirror else sheet

def reach(g,h):
    queue=[(0,0)]
    visited=set(queue)
    for x,s in queue:
        for i,p in enumerate(g):
            y=(p[x],s^(h>>(2*x+i)&1))
            if y not in visited:
                visited.add(y)
                queue.append(y)
    return len(visited)

BASE=[1,2,4,8]
HAM=BASE+[7,11,13]  # systematic [7,4,3], column syndromes distinct
def decode(qs,ys):
    ds=[sum(parity(s&q)!=y for q,y in zip(qs,ys)) for s in range(16)]
    best=min(ds)
    return [s for s,d in enumerate(ds) if d==best]

def protocol(kind):
    if kind=='adaptive':
        yes=[]
        for q in BASE+[15]:
            if (yield q):
                yes.append(q)
                if len(yes)==2:return 1
        if not yes:return 0
        return (yield yes[0])
    queries={'plain':BASE,'majority':[q for q in BASE for _ in range(3)],'hamming':HAM}[kind]
    replies=[]
    for q in queries:replies.append((yield q))
    s=decode(queries,replies)
    assert len(s)==1
    return int(bool(s[0]))

def play(kind,answers,lie=-1):
    a=protocol(kind)
    q=next(a)
    asked=[]
    while True:
        y=answers[q]^int(len(asked)==lie)
        asked.append(q)
        try:q=a.send(y)
        except StopIteration as e:return e.value,asked

def exact():
    out=[['map','A','B','flips','syndrome','reachable','loop_lengths']]
    data=[['map','syndrome','protocol','clean_correct','worst_case_correct','clean_reads','max_reads','clean_moves','max_moves']]
    for idx,(g,loops) in enumerate(maps()):
        words=[make_word(q,loops) for q in range(16)]
        lens=list(map(len,words))
        counts=Counter()
        for h in range(64):
            answers=[travel(g,h,w) for w in words]
            s=sum(answers[q]*q for q in BASE)
            cells=reach(g,h)
            assert all(y==parity(q&s) for q,y in enumerate(answers))
            assert cells==(6 if s else 3)
            assert all(travel(g,h,w,True)==0 for w in words)
            counts[s]+=1
            out.append([idx,*g,h,s,cells,tuple(lens[q] for q in BASE)])
            if counts[s]>1:continue # identical full response function
            for kind in ['plain','majority','hamming','adaptive']:
                runs=[play(kind,answers,i) for i in range(-1,12)]
                costs=[sum(lens[q] for q in qs) for _,qs in runs]
                ok=[int(bool(x)==bool(s)) for x,_ in runs]
                data.append([idx,s,kind,ok[0],min(ok),len(runs[0][1]),max(len(z) for _,z in runs),costs[0],max(costs)])
        assert len(counts)==16 and set(counts.values())=={4}
    save('worlds',out)
    save('exact',data)
    print('worlds',len(out)-1)
    for kind in ['plain','majority','hamming','adaptive']:
        sub=[r for r in data[1:] if r[2]==kind]
        print(kind,len(sub),sum(r[4] for r in sub),[max(r[i] for r in sub) for i in [6,8]],sum(r[7] for r in sub)/len(sub))
if __name__=='__main__':exact()
