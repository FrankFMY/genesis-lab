"""Reconstruct the four-dimensional count by gluing opposite 3-faces, and independently validate the witnesses."""
from decision import W
from pathlib import Path
from functools import lru_cache
import csv,json
def glue():
    count=0
    for low in W:
        for high in W:
            links=[1<<i for i in range(8)]
            for i,a in enumerate(low):
                for j,b in enumerate(high):
                    if i!=j and not ((i^j)&~(a^b)):
                        links[i]|=1<<j;links[j]|=1<<i
            components=0;free=255
            while free:
                components+=1
                front=free&-free
                while front:
                    m=front&-front
                    free^=m
                    front=(front|links[m.bit_length()-1])&free
            count+=2**components
    return count
def canon(prefix,n):
    if len(prefix)==n:
        yield prefix
    else:
        for c in 'ABCD'[:len(set(prefix))+1]:
            if prefix and prefix[-1]==c:continue
            yield from canon(prefix+c,n)
@lru_cache(None)
def validate(desc):
    w=tuple(int(x,16) for x in desc)
    assert w[0]==0 and len(w)==16
    # every subcube, including all 4-dimensional fixed point equations with constant coordinates
    for free in range(16):
        for v in range(16):
            if v&free:continue
            assert sum(1 for x in range(16) if x&~free==v and (w[x]&free)==(x&free))==1
    # also all 256 local functions with arbitrary NOT, copy and constants
    from itertools import product
    for funcs in product(range(4),repeat=4):
        assert sum(sum(((funcs[i]>>(y>>i&1))&1)<<i for i in range(4))==x for x,y in enumerate(w))==1
    return w
def main():
    n=glue();print('independent count',n);assert n==5541744
    gen=canon('',14);count=0
    with open('excluded4.csv') as f:
        for row in csv.DictReader(f):
            path=row['word']
            if len(path)!=14:continue
            assert path==next(gen)
            w=validate(row['law']);s=int(row['start'])
            for c in path:
                mask=1<<'ABCD'.index(c)
                s=(s&~mask)|(w[s]&mask)
            assert w[s]!=s
            count+=1
    assert next(gen,None) is None
    print('verified',count,'counterexamples,',validate.cache_info().currsize,'different laws')
    Path('check4.json').write_text(json.dumps(dict(total=n,words=count,used_laws=validate.cache_info().currsize),indent=2))
if __name__=='__main__':main()
