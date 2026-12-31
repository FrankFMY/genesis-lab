"""Small shared utilities. All probabilities in the theory tables are rational."""
import csv
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
M = 4
T = 32


def save(name, rows):
    RESULTS.mkdir(exist_ok=True)
    rows = list(rows)
    with (RESULTS / (name + ".csv")).open("w", newline="") as out:
        w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def read(name):
    with (RESULTS / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def codes(table):
    return tuple(2*((table >> i) & 1)-1 for i in range(4))


def collision(xs):
    return sum(k*k for k in Counter(xs).values())


def materialized(table, sign=0):
    # Four equiprobable (U,X) pairs per tag. Sign recodes Y, independently of U.
    self_words = (0 ^ sign, 0 ^ sign, 3 ^ sign, 3 ^ sign)
    other_words = (0,1,2,3)
    if table is None:
        return self_words, other_words
    f = codes(table)
    return tuple(f[i] for i in self_words), tuple(f[i] for i in other_words)


def ratio(num, den):
    return f"{num/den:.12f}"
