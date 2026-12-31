"""Generator interface. Input: only the tuple of lamp values including start."""
import random
from itertools import product

def words(k):
    n=1
    while True:
        yield from product(range(k),repeat=n)
        n+=1

def learner(k,budget,policy,seed):
    rng=random.Random(seed)
    cache={}
    spent=0
    history=[]
    current=((0,),((0,)*k,))
    def query(w):
        nonlocal spent
        if w in cache:return cache[w]
        if spent+1+len(w)>budget:raise Limit
        trace=yield w
        spent+=len(w)+1
        for i,b in enumerate(trace):
            prefix=w[:i]
            if prefix in cache and cache[prefix]!=b:raise Unstable
            cache[prefix]=b
        return cache[w]

    tests=[()]
    seq=words(k)
    retained=[()]
    try:
        while True:
            # Close the table by giving each new observation signature an access word.
            ids={}
            access=[]
            def identify(w):
                sig=[]
                for e in tests:
                    sig.append((yield from query(w+e)))
                sig=tuple(sig)
                if sig not in ids:
                    ids[sig]=len(ids)
                    access.append(w)
                return ids[sig]
            for old in retained:yield from identify(old)
            rows=[]
            for w in access:
                row=[]
                for a in range(k):
                    row.append((yield from identify(w+(a,))))
                rows.append(tuple(row))
            current=(tuple(cache[w] for w in access),tuple(rows))
            retained=access[:]
            history.append([spent,len(access),None,None])
            if policy=='close':break
            def disagree(w):
                state=0
                for t,a in enumerate(w,1):
                    state=rows[state][a]
                    if cache[w[:t]]!=current[0][state]:return w[:t]
                return None
            # Reuse old measurements. All strategies get this same check.
            bad=next((v for w in cache if (v:=disagree(w)) is not None),None)
            short=iter(())
            if policy=='target':
                def suite():
                    for length in range(2,7):
                        todo=[p+mid+e for p in access for mid in product(range(k),repeat=length) for e in tests]
                        rng.shuffle(todo)
                        yield from todo
                short=suite()
            while bad is None:
                if policy=='bfs':w=next(seq)
                else:
                    w=next(short,None)
                    if w is None:w=tuple(rng.randrange(k) for _ in range(rng.randint(1,18)))
                if w in cache:continue
                yield from query(w)
                bad=disagree(w)
            # If prefix i is replaced by its access word, outputs differ at
            # some adjacent pair i,i+1. Learn the remaining suffix as a test.
            state=0
            before=cache[bad]
            for i,a in enumerate(bad):
                state=rows[state][a]
                e=bad[i+1:]
                after=yield from query(access[state]+e)
                if before!=after:
                    assert e not in tests
                    tests.append(e)
                    history[-1][2:]=[bad,e]
                    break
                before=after
            else:raise AssertionError('No witness')
    except Limit:pass
    except Unstable:return current,spent,history,'unstable'
    return current,spent,history,'complete' if policy=='close' else 'budget'
class Limit(Exception):pass
class Unstable(Exception):pass
