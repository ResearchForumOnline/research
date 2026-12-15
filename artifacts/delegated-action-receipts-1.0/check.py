"""Enumerate two-attempt delivery histories. Standard library only, Python 3.10+."""
from collections import Counter
from itertools import permutations, product
from math import factorial, prod
import csv
import json
from pathlib import Path

# The original label is fixed before any interleaving or reconstruction.
# The duplicate is an exact repeat. Conflict has two distinct response types.
INPUTS = {
    "silent": ("missing", ""),
    "reply": ("returned", "R"),
    "error": ("failure_reported", "F"),
    "uncertain": ("unknown", "U"),
    "repeat": ("returned", "RR"),
    "disagree": ("conflict", "RF"),
}
STATUS = {"R": "returned", "F": "failure_reported", "U": "unknown"}
METHODS = ("last_for_action", "last_for_attempt", "set_for_attempt")


def resolve(values):
    """Return a single observation, a gap, or an explicit disagreement."""
    distinct = set(values)
    if not distinct:
        return "missing"
    if len(distinct) > 1:
        return "conflict"
    return STATUS[next(iter(distinct))]


def reconstruct(trace):
    """One shared action and two known intent IDs, even for empty traces."""
    groups = [[v for attempt, v in trace if attempt == i] for i in (0, 1)]
    last = STATUS[trace[-1][1]] if trace else "missing"
    return {
        "last_for_action": (last, last),
        "last_for_attempt": tuple(STATUS[g[-1]] if g else "missing" for g in groups),
        "set_for_attempt": tuple(resolve(g) for g in groups),
    }


def enumerate_histories(rows):
    metrics = {m: Counter(wrong_histories=0, wrong_labels=0, false_returns=0,
                          pairs_with_an_error=0, order_sensitive_pairs=0) for m in METHODS}
    history_count = 0
    lengths = Counter()
    for pair in product(INPUTS, repeat=2):
        labels = tuple(INPUTS[p][0] for p in pair)
        events = [(i, v) for i, name in enumerate(pair) for v in INPUTS[name][1]]
        orders = sorted(set(permutations(events)))
        predictions = {m: set() for m in METHODS}
        for trace in orders:
            history_count += 1
            lengths[len(trace)] += 1
            predicted_pairs = reconstruct(trace)
            rows.append([*pair, " ".join("AB"[i] + v for i, v in trace) or "empty",
                         *labels, *(v for m in METHODS for v in predicted_pairs[m])])
            for m, result in predicted_pairs.items():
                predictions[m].add(result)
                metrics[m]["wrong_histories"] += result != labels
                for predicted, actual in zip(result, labels, strict=True):
                    metrics[m]["wrong_labels"] += predicted != actual
                    metrics[m]["false_returns"] += predicted == "returned" and actual != "returned"
        for m, seen in predictions.items():
            metrics[m]["pairs_with_an_error"] += seen != {labels}
            metrics[m]["order_sensitive_pairs"] += len(seen) > 1
    return {
        "input_pairs": len(INPUTS) ** 2,
        "histories": history_count,
        "labels": 2 * history_count,
        "histories_by_length": {str(k): v for k, v in sorted(lengths.items())},
        "methods": metrics,
    }


def check_counts(data):
    # Multinomial counts: n! / product of symbol factorials.
    # For one attempt the sum of the reciprocal denominators by length
    # is 1 + 3x + (1/2 + 1)x^2. Square it for two labelled attempts.
    if data["histories_by_length"] != {"0": 1, "1": 6, "2": 24, "3": 54, "4": 54}:
        raise ValueError("delivery counts differ from the independent length calculation")
    # Only seven pairs have equal single-valued labels: 1+2^2+1+1.
    # The 11 pairs containing a contradiction defeat per-attempt overwrites.
    for m, expected in zip(METHODS, (29, 11, 0), strict=True):
        if data["methods"][m]["pairs_with_an_error"] != expected:
            raise ValueError("pattern pair count mismatch for " + m)

    # Independent check without generating orders. An event type with c copies
    # occupies the last position in exactly c/n of its multiset's orders.
    totals = Counter()
    for a, b in product(INPUTS.values(), repeat=2):
        events = a[1] + b[1]
        n = len(events)
        counts = [c for _, part in (a, b) for c in Counter(part).values()]
        orders = factorial(n) // prod(factorial(c) for c in counts)
        for target, _ in (a, b):
            for kind, copies in Counter(events).items():  # empty history has no last event
                if STATUS[kind] != target:
                    totals["action_wrong"] += orders * copies // n
                    if kind == "R":
                        totals["action_false"] += orders * copies // n
            if target == "conflict":
                totals["attempt_wrong"] += orders
                totals["attempt_false"] += orders // 2  # R and F are symmetric here
    for scope in ("action", "attempt"):
        method = data["methods"]["last_for_" + scope]
        if (method["wrong_labels"], method["false_returns"]) != (
            totals[scope + "_wrong"], totals[scope + "_false"]
        ):
            raise ValueError("last-position count mismatch for " + scope)


def table():
    """Return summary and the independently readable per-history rows."""
    rows = [["input_A", "input_B", "delivery", "target_A", "target_B",
             *(m + "_" + i for m in METHODS for i in "AB")]]
    observed = enumerate_histories(rows)
    check_counts(observed)
    return observed, rows


if __name__ == "__main__":
    observed, rows = table()
    print(json.dumps(observed, indent=2, sort_keys=True))
    expected = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
    if observed != expected:
        raise SystemExit("Reproduction failed: the committed results differ.")
    with Path(__file__).with_name("histories.csv").open(encoding="utf-8", newline="") as stream:
        if list(csv.reader(stream)) != rows:
            raise SystemExit("Reproduction failed: the committed histories differ.")
    print("Verified results.json and histories.csv")
