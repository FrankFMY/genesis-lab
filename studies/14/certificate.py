"""Small self-contained checks for Genesis 14.0. No result files or project imports."""
from itertools import permutations, product, combinations
from collections import defaultdict, Counter
from math import prod
from functools import lru_cache

# Coordinates here are delays, not the original arbitrary clock labels.
# R subtracts one. During an event the struck clock exchanges delays 2 and 4.
def step(d,hit=False):
    return ({2:4,4:2}.get(d,d) if hit else (d-1)%5)
@lru_cache(None)
def hit(d,phase):
    for tick in range(1,11):d=step(d,tick==phase)
    return d
def change(t,x,phase):
    return tuple(hit(u,phase)if i==x else u for i,u in enumerate(t))
def blocks(d,word):
    for p in word:
        for tick in ((2,3)if p=='p'else(3,2)):d=hit(d,tick)
    return d
def response(x,y):return '+' if x<y else '-'if x>y else '='
def partition():
    # Project onto two addresses. The result extends to any n >= 2.
    row=lambda u,v:response(u,v)
    def signature(h,k):
        if k==0:return row(*h)
        return row(*h)+''.join(signature(tuple(blocks(t,f)if j==i else t for j,t in enumerate(h)),k-1)for i in (0,1)for f in 'pq')
    for k in range(3):
        split=defaultdict(list)
        for h in product(range(5),repeat=2):split[signature(h,k)].append(''.join(map(str,h)))
        assert len(split)==[3,23,25][k]
        if k==1:assert sorted(v for v in split.values()if len(v)>1)==[['00','11'],['33','44']]
    return [dict(pair=str(a)+str(b),now=signature((a,b),0),one=signature((a,b),1),two=signature((a,b),2))for a,b in product(range(5),repeat=2)]
def check():
    assert [hit(i,2)for i in range(5)]==[4,2,3,1,0]
    assert [hit(i,3)for i in range(5)]==[1,0,3,4,2]
    allwords=[''.join(w)for w in product('pq',repeat=6)]
    for x in range(5):
        assert {blocks(x,w)for w in allwords}==set(range(5))
        assert blocks(x,'ppppp')==x
    freq=Counter(hit(blocks(hit(0,2),w),2)for w in allwords)
    assert [freq[k]for k in range(5)]==[13,17,12,4,18]
    assert sum(prod(freq[x] for x in h) for h in permutations(range(5),4))==2404224
    for extra in (0,5,50):
        assert blocks(0,'p'*(3+extra)+'q'+'p'*(3+extra))==0
        assert blocks(0,'p'*(4+extra)+'q'+'p'*(2+extra))==4
    print('Balanced histories, windows and all 25 two-clock continuations checked.',len(partition()))
    print('One-step collisions only at 00 vs 11 and 33 vs 44. Two steps separate all pairs.')
def demo():
    # One independent reconstruction of the recurring episode using times.
    h=[(4,0,0,0),(0,0,0,0)]
    menu=[(2,3),(0,3),(1,3),(0,1),(0,2),(1,2)]
    phase=[2,3,2,2,3,2]
    seen={};flips=[];i=0
    while (*h,i%6)not in seen:
        seen[(*h,i%6)]=i
        j=i%6;u=i%2;a,b=menu[j];x=h[u]
        if x[a]!=x[b]:
            w=a if x[a]<x[b]else b
            h[u]=change(x,w,phase[j]);h[1-u]=change(h[1-u],w,5-phase[j])
            if len(set(x))==4 and min(x)==x[w] and h[u][w]>max(x):
                flips.append(i)
                if i==68:assert w==3 and x==(1,3,2,0) and h[u]==(1,3,2,4)
        i+=1
    assert (i,seen[(*h,i%6)],flips)==(72,48,[14,44,68])
    print('Joint trajectory checked. Tail 48, period 24, recurring change at 68 + 24k.')
def switch2():
    # Optimize all fixed two-response catalogues, including cyclic tournaments.
    masks=[sum((p[x]<p[y])<<i for i,(x,y)in enumerate(combinations(range(4),2)))for p in permutations(range(4))]
    best=min(sum(min((a^t).bit_count(),(b^t).bit_count())for t in masks)for a,b in combinations(range(64),2))
    assert 144-best==100
    print('Best two-mode catalogue gets 100 out of 144 pair questions.')
if __name__=='__main__':
    assert __debug__
    check();demo();switch2()
