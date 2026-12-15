"""Recompute QKE tables offline. Python 3.10+, standard library. SPDX-License-Identifier: MIT"""
import argparse
import csv
import hashlib
import io
import itertools
import math
from fractions import Fraction as R
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRID = tuple(R(i) for i in range(1, 9))
SOURCE_HASH = "f331d768e016c4894f335fbcce1e98ea4b3927334258616fbbf452063cf8a46a"


def products(q, eta, theta):
    return q * eta, q * theta


def jet(a, b):
    """Linear and cubic Taylor coefficients in the normalized subfamily."""
    return a, a**3 / 3 - a*a / 2 - a*b


def invert(linear, cubic):
    if linear == 0:
        raise ValueError("zero slope")
    return linear, linear**2 / 3 - linear / 2 - cubic / linear


def response(x, q, eta, theta):
    return math.log1p(eta*q*x) * (x + math.exp(-theta*q*x*x))


def catalogue():
    groups = {}
    for t in itertools.product(GRID, repeat=3):
        p = products(*t)
        assert invert(*jet(*p)) == p
        groups.setdefault(p, []).append(t)
    rows = [["a", "b", "multiplicity", "possible_Q_in_1_to_8"]]
    for (a, b), members in sorted(groups.items()):
        qs = [t[0] for t in members]
        # Independent divisor test, with the grid limits on both factors.
        assert qs == [q for q in GRID if a % q == b % q == 0 and max(a, b) <= 8*q]
        rows.append([a, b, len(qs), " ".join(map(str, qs))])
    assert sum(row[2] for row in rows[1:]) == 512
    return rows


def designs():
    rows = [["design", "distinct_observations", "singleton_triples", "ambiguous_triples",
             "indistinguishable_pairs", "largest_class"]]
    for name in ("baseline", "double_Q", "add_one_to_Q", "known_eta", "known_theta"):
        features = {}
        for q, e, t in itertools.product(GRID, repeat=3):
            a, b = products(q, e, t)
            extra = {"baseline": (), "double_Q": (2*a,), "add_one_to_Q": (a+e,),
                     "known_eta": (e,), "known_theta": (t,)}[name]
            key = jet(a, b) + extra
            features[key] = features.get(key, 0) + 1
            if name == "add_one_to_Q":
                assert a / (extra[0]-a) == q
        sizes = list(features.values())
        singles = sizes.count(1)
        rows.append([name, len(sizes), singles, 512-singles,
                     sum(math.comb(k, 2) for k in sizes), max(sizes)])
    assert rows[1][1:] == rows[2][1:] and rows[1][1] < 512
    assert all(row[1] == 512 for row in rows[3:])
    return rows


def noise():
    eps = R(1, 100)
    rows = [["relative_shift", "min_denominator_over_a", "max_relative_error",
             "max_error_pct"]]
    for r in (R(1, 100), R(1, 50), R(1, 40), R(1, 20), R(1, 10), R(1, 4), R(1), R(4)):
        low = r - (2+r)*eps
        if low <= 0:
            # The allowed error box reaches a pole. Corners alone would miss it.
            assert (1+r)*(1-eps) <= 1+eps
            rows.append([r, low, "unbounded", "unbounded"])
            continue
        bound = 2*eps*(1+r)/low
        errors = [abs(r*(1+u)/((1+r)*(1+v)-(1+u)) - 1)
                  for u, v in itertools.product((-eps, eps), repeat=2)]
        assert max(errors) == bound
        rows.append([r, low, bound, f"{float(100*bound):.2f}"])
    return rows


def curves():
    rows = [["x", "Q1_eta4_theta6", "Q2_eta2_theta3", "Q2_eta4_theta6"]]
    for i in range(65):
        x = i / 32
        y = [response(x, *t) for t in ((1, 4, 6), (2, 2, 3), (2, 4, 6))]
        assert y[0] == y[1]
        rows.append([x, *(format(v, ".10f") for v in y)])
    assert rows[33][1] != rows[33][-1]
    return rows


def emit(name, rows, write):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    path = HERE / name
    if write:
        path.write_bytes(buf.getvalue().encode())
    elif path.read_text(encoding="utf-8") != buf.getvalue():
        raise SystemExit("Mismatch in " + name)
    print(name, len(rows)-1, "data rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate CSV files")
    parser.add_argument("--source", type=Path, help="optional raw 19 November 2024 source file")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active.")
    if args.source:
        data = args.source.read_bytes()
        assert hashlib.sha256(data).hexdigest() == SOURCE_HASH
        assert data.splitlines()[168].startswith(b"F(x, Q) = ")
        print("Pinned source bytes and line 169 verified.")
    for filename, fn in [("classes.csv", catalogue), ("designs.csv", designs),
                         ("conditioning.csv", noise), ("curves.csv", curves)]:
        emit(filename, fn(), args.write)


if __name__ == "__main__":
    main()
