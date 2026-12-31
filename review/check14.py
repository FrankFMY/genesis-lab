"""Recompute the finite parts of the clock note from raw tick rules. Python 3.10+."""
from itertools import combinations, product

FREE, HIT = (1, 3, 0, 4, 2), (0, 4, 2, 3, 1)
D = range(5)


def delay(x):
    for t in D:
        if x == 0:
            return t
        x = FREE[x]
    raise ValueError("silent clock")


def operation(word):
    # Number each ten-tick segment from 1. Return the map in delay coordinates.
    image = [None] * 5
    for start in D:
        s = start
        for phase in word:
            for t in range(1, 11):
                s = (HIT if t == phase else FREE)[s]
        image[delay(start)] = delay(s)
    return tuple(image)


P, Q = operation((2, 3)), operation((3, 2))


def observe(x):
    return tuple((a > b) - (a < b) for a, b in combinations(x, 2))


def move(x, i, op):
    return x[:i] + (op[x[i]],) + x[i + 1:]


def trajectory(x, word):
    yield observe(x)
    for i, op in word:
        x = move(x, i, op)
        yield observe(x)


def separate(n):
    states = list(product(D, repeat=n))
    words = [()]
    steps = list(product(range(n), (P, Q)))
    sizes = []
    for depth in range(3):
        if depth:
            words += [w + (a,) for w in words if len(w) == depth - 1 for a in steps]
        signatures = {tuple(tuple(trajectory(x, w))[-1] for w in words) for x in states}
        sizes.append(len(signatures))
    return sizes


def preset():
    # Up to renaming there are five address patterns for exactly three updates.
    # Include one representative of all untouched addresses if any exist.
    checked = 0
    for pattern in ("000", "001", "010", "011", "012"):
        used = len(set(pattern))
        for n in (used, used + 1):
            if n < 2:
                continue
            best = 0
            for ops in product((P, Q), repeat=3):
                word = list(zip(map(int, pattern), ops))
                seen = {tuple(trajectory(x, word)) for x in product(D, repeat=n)}
                best = max(best, len(seen))
                checked += 1
            print(pattern, n, best, "of", 5**n)
            assert best < 5**n
    assert checked == 72


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    assert P == (2, 3, 4, 0, 1) and Q == (2, 4, 1, 0, 3)
    print("P", P, "Q", Q)
    for n, expected in ((2, [3, 23, 25]), (4, [75, 623, 625])):
        sizes = separate(n)
        assert sizes == expected
        print("n", n, "pairwise partitions", sizes)
    # A preset star of comparisons recovers the initial tuple without resetting.
    for a, b in product(D, repeat=2):
        history = [t[0] for t in trajectory((a, b), [(0, P)] * 4)]
        b0 = history.count(-1)
        a0 = (b0 - 2 * history.index(0)) % 5
        assert (a, b) == (a0, b0)
    print("pattern  n  max distinct transcripts over 8 words")
    preset()
    print("All checks passed.")


if __name__ == "__main__":
    main()
