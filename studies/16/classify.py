"""Exact gate classification. Keys such as 122 are parts 1,2,2 (q <= 9)."""
import csv
from collections import defaultdict, Counter
from fractions import Fraction as F
from math import factorial, prod
from pathlib import Path
import random

R = Path("results")


def save(name, rows):
    rows = list(rows)
    with (R / (name + ".csv")).open("w", newline="") as out:
        w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def raw():
    with (R / "counts.csv").open() as f:
        for x in csv.DictReader(f):
            r, q, _, w, n, v, h, t, vv, vh = map(int, x.values())
            p = x["parts"]
            assert q == sum(map(int, p)) and n == 2**(len(p)+1)
            assert w * prod(factorial(int(i)) for i in p) * prod(factorial(i) for i in Counter(p).values()) == factorial(q)
            yield r, q, len(p), p, w*n, n, v, h, t, vv, vh


def table(r):
    return tuple((r >> (2*i)) & 3 for i in range(4))


def bits(g):
    return tuple((g >> i) & 1 for i in range(4))


def distributions():
    groups = defaultdict(list)
    for r,q,d,p,N,n,v,h,t,vv,vh in raw():
        for coupled in (1,0):
            # Quantities on pairs of final head bits, in order 00 01 10 11.
            # When starts are independent, V and H are independent given the word.
            m = 1 if coupled else n
            both = t if coupled else vh
            live = (m*(N-v-h)+both, m*h-both, m*v-both, both)
            shared = v if coupled else vv
            sham = (m*(N-2*v)+shared, m*v-shared, m*v-shared, shared)
            assert min(*live,*sham) >= 0 and sum(live)==sum(sham)==N*m
            groups[r,coupled].append((q,d,p,N*m,live,sham))
    return groups


def assess(rows, g):
    G = bits(g)
    bysize, byd, ghost = defaultdict(list), defaultdict(set), set()
    for q,d,_,n,L,S in rows:
        a = F(sum(v for i,v in enumerate(L) if G[i]), n)
        b = F(sum(v for i,v in enumerate(S) if G[i]), n)
        bysize[q,d].append(a)
        byd[d].add(a)
        ghost.add(b)
    def direction(lo,hi):
        up,down = True,True
        for q in range(lo,hi+1):
            for d in range(1,q):
                x,y = bysize[q,d],bysize[q,d+1]
                up &= max(x) < min(y)
                down &= min(x) > max(y)
                if not up and not down:
                    return 0
        return int(up)-int(down)
    a,b = direction(2,5),direction(6,9)
    strict = a if a==b else 0
    exact = int(all(len(s)==1 for s in byd.values()))
    neutral = int(len(ghost)==1 and ghost==byd[1])
    strong = strict if exact and neutral else 0
    curve = ' '.join(str(next(iter(byd[d]))) for d in range(1,10)) if exact else ''
    return dict(small=a,large=b,strict=strict,only_d=exact,sham=neutral,strong=strong,curve=curve)


def main():
    stats = []
    for (r,c),rows in sorted(distributions().items()):
        assert len(rows)==95
        for g in range(16):
            stats.append(dict(rule=r,gate=g,coupled=c,reversible=int(len(set(table(r)))==4),
                              **assess(rows,g)))
    save("gates",stats)
    out = []
    for c in (1,0):
        for label,check in [('all',lambda w:True), ('V',lambda w:w['gate']==12),
                            ('reversible',lambda w:w['reversible']),
                            ('one_hot',lambda w:w['gate'].bit_count()==1)]:
            s = [w for w in stats if w['coupled']==c and check(w)]
            for metric in ('small','large','strict','strong'):
                h = Counter(w[metric] for w in s)
                out.append(dict(coupled=c,scope=label,metric=metric,total=len(s),up=h[1],down=h[-1],other=h[0]))
    save("summary",out)
    seed=int(Path("seeds.txt").read_text().split()[0])
    pool=[x for x in stats if x['coupled'] and x['strong']==1]
    if pool:
        chosen=random.Random(seed).choice(pool)
        print("draw", chosen,table(chosen['rule']),bits(chosen['gate']))
        save('draw',[chosen])
    print("coupled increasing",[(x['rule'],x['gate']) for x in pool])
    print("families",Counter(x['curve'] for x in pool))
    print("independent",[(x['rule'],x['gate']) for x in stats if not x['coupled'] and x['strong']==1])


if __name__=="__main__":
    main()
