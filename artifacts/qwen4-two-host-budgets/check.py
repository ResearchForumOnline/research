"""Check the saved Qwen4 results with two independent counting methods.

Run with Python 3.10+ from any directory. No network, packages or inference.
SPDX-License-Identifier: MIT
Copyright (c) 2026 Shafaet Brady Hussain
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent.parent / "papers/local-language-models-2026/qwen4.csv"
DIGEST = "cf2e9b43cfc32e9e3d170a165a66e7673d749cb44b6011741519eabb3a70c066"
MODELS = ("Runtime", "Research v1", "Research v2")
HOSTS = ("windows", "kaggle")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_runs():
    # Ignore working-copy newline conversion only. Check the original LF bytes.
    page = (HERE / "explore.html").read_text(encoding="utf-8")
    tag = '<script type="text/plain" id="cases">'
    require(page.count(tag) == 1, "Expected one copy of the CSV")
    text = page.split(tag, 1)[1].split("</script>", 1)[0]
    require(hashlib.sha256(text.encode()).hexdigest() == DIGEST, "CSV digest mismatch")
    if ARCHIVE.is_file():
        require(ARCHIVE.read_text(encoding="utf-8") == text, "Archive and chart differ")
    rows = list(csv.DictReader(io.StringIO(text)))
    runs = {}
    groups = {}
    for row in rows:
        model, task, host = (row[k] for k in ("release", "task", "host"))
        key = model, task, host
        require(key not in runs, f"Duplicate result {key}")
        require(row["correct"] in ("0", "1"), f"Invalid pass flag {key}")
        require(groups.setdefault(task, row["category"]) == row["category"], task)
        runs[key] = row["correct"] == "1", int(row["completion"]), int(row["milliseconds"])
    require(Counter(groups.values()) == {"tools": 20, "reasoning": 16}, "Task groups")
    require(set(runs) == set(product(MODELS, groups, HOSTS)), "Incomplete design")
    return runs, tuple(groups)


def direct(runs, tasks, model, cap, ms):
    """Filter each host independently, then intersect the passing task IDs."""
    passed = []
    for host in HOSTS:
        ids = set()
        for task in tasks:
            ok, cost, elapsed = runs[model, task, host]
            if ok and cost <= cap and elapsed <= ms:
                ids.add(task)
        passed.append(ids)
    return passed[0] & passed[1]


def breakpoints(runs, tasks):
    """For joint successes take separate worst observed costs across hosts."""
    bounds = {}
    for model, task in product(MODELS, tasks):
        w, k = (runs[model, task, host] for host in HOSTS)
        if w[0] and k[0]:
            bounds[model, task] = max(w[1], k[1]), max(w[2], k[2])
    return bounds


def verify(runs, tasks):
    bounds = breakpoints(runs, tasks)
    caps = {0} | {c for c, _ in bounds.values()}
    times = {0} | {s for _, s in bounds.values()}
    require((len(caps), len(times)) == (34, 59), "Threshold counts")
    comparisons = [Counter(), Counter()]
    for cap, ms in product(caps, times):
        counts = []
        for model in MODELS:
            ids = direct(runs, tasks, model, cap, ms)
            via_max = {task for (m, task), (c, s) in bounds.items()
                       if m == model and c <= cap and s <= ms}
            require(ids == via_max, f"Disagreement at {model}, {cap}, {ms}")
            counts.append(len(ids))
        for i, baseline in enumerate(counts[:2]):
            comparisons[i][(counts[2] > baseline) - (counts[2] < baseline)] += 1
        require(counts[2] >= counts[0], "Runtime leads")
        exception = cap >= 15 and 3656 <= ms < 4063
        require((counts[1] > counts[2]) == exception, "Unexpected v1 advantage")
        if exception:
            require(counts == [0, 1, 0], "Exception size")
            require(direct(runs, tasks, MODELS[1], cap, ms) == {"project_kind"}, "Task")
    require(comparisons == [{1: 1779, 0: 227}, {1: 1757, 0: 219, -1: 30}], "Totals")
    checks = {
        (0, 0): [0, 0, 0], (14, 4000): [0, 0, 0], (15, 3655): [0, 0, 0],
        (15, 3656): [0, 1, 0], (128, 4000): [0, 1, 0], (15, 4062): [0, 1, 0],
        (15, 4063): [0, 1, 1], (128, 30000): [13, 12, 24], (640, 121000): [16, 16, 26]
    }
    for pair, expected in checks.items():
        actual = [len(direct(runs, tasks, m, *pair)) for m in MODELS]
        require(actual == expected, f"Boundary check {pair}")
    print(f"Verified {len(runs)} records, {len(tasks)} tasks and {len(caps)*len(times):,} threshold pairs.")
    for label, values in zip(MODELS, comparisons):
        print(f"v2 vs {label}: {values[1]} ahead, {values[0]} tied, {values[-1]} behind")
    print("v1 leads only at >=15 tokens and 3656 <= milliseconds < 4063.")


def nonnegative(value):
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("Enter a nonnegative integer")
    return number


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokens", type=nonnegative, default=128, help="Per task and host")
    parser.add_argument("--ms", type=nonnegative, default=30000, help="Per task and host")
    parser.add_argument("--list", action="store_true", help="Show all qualifying tasks")
    args = parser.parse_args()
    records, names = read_runs()
    verify(records, names)
    print(f"\nAt most {args.tokens} completion tokens and {args.ms} ms per task on each host")
    for release in MODELS:
        passed = direct(records, names, release, args.tokens, args.ms)
        print(f"{release:12} {len(passed):2}/{len(names)}")
        if args.list:
            print("  " + (", ".join(sorted(passed)) or "(none)"))
