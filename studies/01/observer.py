"""Finite protocol. No world reference, random seed, clock, coordinates or reset."""
def inverse(path):
    return tuple(i ^ 1 for i in reversed(path))

def explore(cap, repeats=1, audit=False, revisit=False):
    """Output commands. Input one bit after each command. 4 installs beacon, 5 reads."""
    assert repeats % 2 == 1
    def probe(word):
        for move in word:
            yield move
        score = 0
        # Negative repeats: sequential rule, stop on a vote margin or after 41 reads.
        for _ in range(repeats if repeats>0 else 41):
            if revisit and _:
                yield 0
                yield 1
            score += 2*(yield 5)-1
            if repeats<0 and abs(score)>=-repeats:
                break
        for move in inverse(word):
            yield move
        return score>0

    yield 4
    if not (yield from probe(())):
        return None
    paths = [()]
    table = []
    i = 0
    while i < len(paths):
        row = []
        for move in range(4):
            candidate = paths[i]+(move,)
            for j, p in enumerate(paths):
                if (yield from probe(candidate+inverse(p))):
                    break
            else:
                if len(paths) == cap:
                    return None
                j = len(paths)
                paths.append(candidate)
            row.append(j)
        table.append(tuple(row))
        i += 1
    if audit:
        for i,row in enumerate(table):
            for d,j in enumerate(row):
                if table[j][d^1] != i:
                    return None
        for i,p in enumerate(paths):
            for j,q in enumerate(paths):
                if (yield from probe(p+inverse(q))) != (i==j):
                    return None
    return tuple(table)
