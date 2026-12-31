"""Enumerate cards directly and test the parity proof. Standard library only."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb


def card(cycles, chosen):
    """Full cycles are negative. A positive integer encodes a path's vertex count."""
    parts = []
    for c in cycles:
        if all(v in chosen for v in c):
            parts.append(-len(c))
            continue
        gap = next(i for i, v in enumerate(c) if v not in chosen)
        run = 0
        for v in c[gap+1:] + c[:gap+1]:
            if v in chosen:
                run += 1
            elif run:
                parts.append(run)
                run = 0
        assert run == 0
    return tuple(sorted(parts))


def check(m):
    # Labelling by rows. In A the two rows are consecutive halves of one cycle.
    vertices = tuple(range(2*m))
    A, B = (vertices,), (vertices[:m], vertices[m:])
    accuracy = []
    for k in range(m + 1):
        a, b = Counter(), Counter()
        for subset in combinations(vertices, k):
            s = frozenset(subset)
            x, y = card(A, s), card(B, s)
            a[x] += 1
            b[y] += 1
            j = next((i for i in range(m) if i not in s and i + m not in s), None)
            if j is not None:
                # Swap rows strictly before the first vacant column.
                z = frozenset((v + m) % (2*m) if v % m < j else v for v in s)
                assert card(B, z) == x
            else:
                assert k == m
                missing = lambda t: sum(p > 0 for p in t)
                assert missing(x) % 2 == 1 and missing(y) % 2 == 0
        keys = a.keys() | b.keys()
        total = comb(2*m, k)
        assert sum(a.values()) == sum(b.values()) == total
        d = sum(abs(a[t] - b[t]) for t in keys)
        assert d == (0 if k < m else 2**(m + 1))
        # Optimise over the full unlabelled types, without assuming parity is optimal.
        accuracy.append(Fraction(sum(max(a[t], b[t]) for t in keys), 2*total))
        if k == m:
            parity = sum(b[t] if sum(p > 0 for p in t) % 2 == 0 else a[t] for t in keys)
            assert accuracy[-1] == Fraction(parity, 2*total)
    assert accuracy[:-1] == [Fraction(1, 2)] * m
    assert accuracy[-1] == Fraction(1, 2) + Fraction(2**(m-1), comb(2*m, m))
    print("m", m, "critical L1", d, "optimal accuracy", accuracy[-1])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    for m in range(3, 10):
        check(m)
