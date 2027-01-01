"""Exact checks for the illustrative geometry and delivery bound in Sections 2, 3 and 7.

Python 3.10+. This script uses only invented coordinates, with no task data.
Copyright 2027 Shafaet Brady Hussain. MIT License.
"""
from fractions import Fraction as F
from itertools import product
from math import ceil


def translate(rect, displacement):
    x0, x1, y0, y1 = rect
    dx, dy = displacement
    return x0 + dx, x1 + dx, y0 + dy, y1 + dy


def overlap(a, b):
    x0, x1, y0, y1 = a
    u0, u1, v0, v1 = b
    return (min(x1, u1) - max(x0, u0), min(y1, v1) - max(y0, v0))


def control(route_shift, obstacle_shift):
    line = translate((0, 10, 0, 0), route_shift)
    route = translate((0, 10, -1, 1), route_shift)
    box = translate((4, 6, F(3, 5), F(8, 5)), obstacle_shift)
    x, y = overlap(route, box)
    return min(overlap(line, box)) >= 0, max(0, x) * max(0, y)


def minimum_captures(n, target):
    return ceil(n * F(target))


if __name__ == "__main__":
    origin, d = (0, 0), (100, -7)
    for delta in product(range(-8, 9), repeat=2):
        assert control(delta, delta) == (False, F(4, 5))
    for r, b in ((origin, origin), (d, d), (d, origin)):
        print(r, b, control(r, b))
    assert control(d, d) == (False, F(4, 5))
    assert control(d, origin) == (False, 0)
    assert minimum_captures(29, "0.20") == 6
    for n in range(1, 6):
        for outcomes in product((None, F(0), F(1, 2), F(1)), repeat=n):
            delivered = [s for s in outcomes if s is not None]
            score = sum(delivered, F(0))
            u = len(delivered)
            assert score / n <= F(u, n)
            if u:
                assert score / n == F(u, n) * (score / u)
    # Section 7.7. Enumerate every partial selection for small examples.
    from itertools import combinations
    pairs = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))
    cases = 0
    for n in range(1, 6):
        for sample in product(pairs, repeat=n):
            # All scores are scaled by two, so margins are integers.
            margins = sorted((b - a for a, b in sample), reverse=True)
            for k in range(n + 1):
                best = max(sum(sample[j][1] - sample[j][0] for j in group)
                           for group in combinations(range(n), k))
                assert best == sum(margins[:k])
                cases += 1
    print("Finite repair controls:", cases)
    print("All checks passed.")
