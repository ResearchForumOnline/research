"""Check the ZBA phase, mirror and anchored reset calculation offline.

SPDX-License-Identifier: MIT
Copyright (c) 2026 Shafaet Brady Hussain
"""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys


I, S, C0, C1 = ((0, 1), (1, 0), (0, 0), (1, 1))
PHASES = ("boundary", "emerging", "entering")
POLARITIES = ("negative", "neutral", "positive")
EVIDENCE = ("rejected", "checked", "claimed", "sealed")


def index(e, p, j):
    return 9 * e + 3 * (p + 1) + j


def require(ok, message):
    if not ok:
        raise AssertionError(message)


class Fibre:
    """Transformations are byte strings. t[x] is the index of the output."""

    def __init__(self, n):
        if n not in (2, 4):
            raise ValueError("Use two or four evidence labels.")
        states = list(product(range(n), (-1, 0, 1), range(3)))
        self.unit = bytes(range(len(states)))
        self.mirror = bytes(index(e, -p, j) for e, p, j in states)
        self.phase = bytes(index(e, p, (j + 1) % 3) for e, p, j in states)
        self.anchors = tuple((index(0, 0, j), index(1, 0, j)) for j in range(3))
        self.group = tuple(bytes(index(e, sign * p, (j + d) % 3) for e, p, j in states)
                           for sign in (1, -1) for d in range(3))

    def validate(self, v):
        if len(v) != len(self.unit) or not set(v) <= {0, 1}:
            raise ValueError(f"Expected {len(self.unit)} binary labels.")
        table = tuple((v[x], v[y]) for x, y in self.anchors)
        if table[0] != I:
            raise ValueError("Boundary anchors must be labelled 0 and 1 respectively.")
        return table

    def predict(self, v):
        """Construct the proposed normal forms directly, without closing words."""
        table = self.validate(v)
        maps = set(table)
        if S in maps and (C0 in maps or C1 in maps):
            maps.update((C0, C1))
        orbit = {bytes(v[x] for x in g) for g in self.group}
        forms = set(self.group)
        for anchors in self.anchors:
            for h in maps:
                lookup = bytes(anchors[i] for i in h)
                for u in orbit:
                    forms.add(bytes(lookup[bit] for bit in u))
        constants = sum(c in maps for c in (C0, C1))
        predicted = 6 + 3 * ((1 + int(S in maps)) * len(orbit) + constants)
        require(len(forms) == predicted, ("normal form collision", v.hex()))
        return forms, table, len(orbit), constants

    def closure(self, v):
        """Direct breadth-first closure using only generator actions on states."""
        a, b = self.anchors[0]
        reset = bytes(b if accepted else a for accepted in v)
        tables = [gen.ljust(256, b"\x00") for gen in (self.mirror, self.phase, reset)]
        distance = {self.unit: 0}
        pending = [self.unit]
        for t in pending:
            for gen in tables:
                new = t.translate(gen)
                if new not in distance:
                    distance[new] = distance[t] + 1
                    pending.append(new)
        return distance

    def audit(self, v):
        forms, table, orbit, constants = self.predict(v)
        closure = self.closure(v)
        require(forms == closure.keys(), ("closure differs", v.hex()))
        ranks = Counter(len(set(t)) for t in closure)
        require(ranks[1] == 3 * constants, ("synchronization differs", v.hex()))
        shortest = min((d for t, d in closure.items() if len(set(t)) == 1), default=None)
        bound = next((j + 2 for j, row in enumerate(table) if row in (C0, C1)), None)
        require(shortest == bound, ("shortest word differs", v.hex()))
        return {
            "validator": "".join(map(str, v)),
            "anchor_rows": ["".join(map(str, row)) for row in table],
            "orbit_size": orbit,
            "monoid_size": len(closure),
            "constant_transformations": ranks[1],
            "shortest_constant_word_length": shortest,
            "rechecks_preserve_both_labels": all(row == I for row in table),
        }


def predicted_histogram(n):
    # Free choices after fixing the six phase-anchor values.
    total, mirror, phase, both = (2 ** k for k in (9*n-6, 6*n-6, 3*n-2, 2*n-2))
    counts = Counter({9: both, 12: phase - both, 15: mirror - both,
                      24: total - phase - mirror + both})
    for r, ways in ((3, mirror), (6, total - mirror)):
        for multiplicity, flips, constants in ((3, 1, 0), (6, 0, 1), (2, 0, 2), (4, 1, 2)):
            counts[6 + 3 * ((1 + flips) * r + constants)] += multiplicity * ways
    require(sum(counts.values()) == 2 ** (9*n-2), "incorrect number of validators")
    return dict(sorted(counts.items()))


def exhaustive_small():
    f = Fibre(2)
    a, b = f.anchors[0]
    free = [i for i in f.unit if i not in (a, b)]
    counts, lengths = Counter(), Counter()
    labels = bytearray(len(f.unit))
    labels[b] = 1
    for assignment in product((0, 1), repeat=len(free)):
        for i, bit in zip(free, assignment):
            labels[i] = bit
        result = f.audit(bytes(labels))
        counts[result["monoid_size"]] += 1
        lengths[result["shortest_constant_word_length"]] += 1
    require(counts == predicted_histogram(2), "18-state histogram disagrees")
    require(lengths == {None: 16384, 3: 32768, 4: 16384}, "18-state shortest lengths disagree")
    return dict(sorted(counts.items())), {str(k or "none"): lengths[k] for k in (None, 3, 4)}


def witnesses(f):
    # Each row pair, with and without a mirror defect. Include the two
    # phase-invariant cases and a mirror-invariant phase defect.
    for rows in product((I, S, C0, C1), repeat=2):
        labels = bytearray(len(f.unit))
        for (a, b), (u, v) in zip(f.anchors, (I, *rows)):
            labels[a], labels[b] = u, v
        yield f.audit(bytes(labels))
        labels[index(0, 1, 0)] = 1
        yield f.audit(bytes(labels))
        if rows == (I, I):
            for extra in ((index(0, 1, 1), index(0, 1, 2)), (index(0, -1, 0),)):
                special = labels.copy()
                for x in extra:
                    special[x] = 1
                yield f.audit(bytes(special))


def check_reference(f):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "zba-1.1"))
    from zba_reference import State
    states = [State(p, j, 0, e) for e, p, j in product(EVIDENCE, POLARITIES, PHASES)]
    v = bytes(s.evidence_status != "rejected" for s in states)
    for i, state in enumerate(states):
        require(state.mirror() == states[f.mirror[i]], ("reference mirror", i))
        require(state.reset() == states[f.anchors[0][v[i]]], ("reference reset", i))
    return f.audit(v)


def report(full=False):
    f = Fibre(4)
    examples = list(witnesses(f))
    sizes = predicted_histogram(4)
    require(set(sizes) == {e["monoid_size"] for e in examples}, "missing size witness")
    data = {
        "reference_with_phase_rotation": check_reference(f),
        "formula_counts_36_states": sizes,
        "direct_witnesses_36_states": examples,
    }
    if full:
        data["enumerated_counts_18_states"], data["verified_lengths_18_states"] = exhaustive_small()
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--full", action="store_true", help="Enumerate 65,536 reduced validators too.")
    mode.add_argument("--check", action="store_true", help="Rebuild and compare the complete published report.")
    mode.add_argument("--validator", help="Check a 36-bit validator in the documented state order.")
    args = parser.parse_args()
    if args.validator is not None:
        if len(args.validator) != 36 or not set(args.validator) <= set("01"):
            parser.error("Supply exactly 36 zeros and ones.")
        try:
            data = Fibre(4).audit(bytes(map(int, args.validator)))
        except ValueError as exc:
            parser.error(str(exc))
    else:
        data = report(args.full or args.check)
    rendered = json.dumps(data, indent=2) + "\n"
    if args.check:
        require(Path(__file__).with_name("results.json").read_text(encoding="utf-8") == rendered,
                "published report differs")
        print("PASS: 65,536 reduced validators, 34 full-size fixtures and the ZBA 1.1 reference.")
    else:
        print(rendered, end="")
