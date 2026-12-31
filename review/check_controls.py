"""Small behavioural controls for the two studies. No project imports or data."""
from fractions import Fraction
from itertools import combinations, permutations, product


def race():
    # A,B,C,D are indices 0,1,2,3. There are no ties between distinct terminals.
    wide, narrow = (0, 1, 2), (3, 3, 3)
    orders = list(permutations(range(4)))
    hits = 0
    for rank in orders:
        arrival = lambda menu: min(rank[i] for i in menu)
        hits += arrival(wide) < arrival(narrow)
    assert hits == 18
    print("14 | aligned", Fraction(hits, 24), "reversed", Fraction(24 - hits, 24))


def edges(parts):
    base = 0
    for n in parts:
        for i in range(n):
            yield {base + i, base + (i + 1) % n}
        base += n


def menu(parts):
    rows = list(edges(parts))
    for k in range(len(rows), 0, -1):
        for selected in combinations(rows, k):
            if len(set.union(*selected)) == 2*k:
                return k


def signal(parts, start):
    rows = list(edges(parts))
    adjacent = [[j for j, r in enumerate(rows) if i != j and r & rows[i]]
                for i in range(len(rows))]
    f = ((0, 1, 2, 2, 0), (1, 1, 1, 2, 2), (1, 2, 2, 2, 2))
    state = [int(i == start) for i in range(len(rows))]
    for _ in range(4 * len(rows)):
        new = [f[state[i]][state[x] + state[y]] for i, (x, y) in enumerate(adjacent)]
        if state == new:
            return state[start] == 2
        state = new
    raise AssertionError("Expected fixed point")


def contest(a, b):
    n = sum(a)
    assert n == sum(b)
    outcomes = [tuple(signal(c, i) for i in range(n)) for c in (a, b)]
    wins = [int(i) - int(j) for i, j in product(*outcomes)]
    score = tuple(Fraction(wins.count(x), n*n) for x in (1, -1, 0))
    print("15 |", a, b, "menus", menu(a), menu(b), "A/B/tie", *score)
    return (menu(a), menu(b)), score


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    race()
    assert contest((6,), (3, 3)) == ((3, 2), (1, 0, 0))
    assert contest((13,), (3, 3, 3, 4)) == ((6, 5), (0, Fraction(4, 13), Fraction(9, 13)))
