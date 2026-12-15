"""Enumerate ideal receipt observations. Python 3.10+, standard library. SPDX-License-Identifier: MIT"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = "SND"  # session, sequence number, digest label
ROSTER = (("A", 1, "p"), ("A", 2, "p"), ("A", 3, "q"),
          ("B", 1, "p"), ("B", 2, "q"), ("B", 3, "p"))
SUBSETS = [s for k in range(4) for s in combinations(range(3), k)]
KEV_HASH = "efe803f6ad8c0da7e5989c87c658b3ebc656f59d9b9bbc47e84506ddfc232c22"


def enumerate_log(roster, fields, loss=False):
    """A history is a vector over labelled offers. An observation is a multiset."""
    n = len(roster)
    keys = [tuple(r[i] for i in fields) for r in roster]
    sizes = sorted(Counter(keys).values(), reverse=True)
    classes = defaultdict(list)
    # 0 absent, 1 accepted with receipt, 2 accepted but receipt lost.
    for history in product(range(3 if loss else 2), repeat=n):
        observation = tuple(sorted(k for k, h in zip(keys, history) if h == 1))
        accepted = tuple(h != 0 for h in history)
        classes[observation].append(accepted)
    assert len(classes) == prod(m+1 for m in sizes)
    counts = [len(members) for members in classes.values()]
    pairs = sum(comb(v, 2) for v in counts)
    resolved = sum(len(group)*sum(len(set(col)) == 1 for col in zip(*group))
                   for group in classes.values())
    if loss:
        assert resolved == sum(m*3**(n-m) for m in sizes)
    else:
        assert 2*pairs == prod(comb(2*m, m) for m in sizes) - 2**n
        assert resolved == sum(m*2**(n-m+1) for m in sizes)
    return [len(classes), pairs, max(counts), resolved, n*sum(counts)]


def summarize(roster):
    out = [["signed_fields", "bucket_sizes", "distinct_logs", "colliding_pairs",
            "max_class", "resolved_complete", "queries_complete", "resolved_loss", "queries_loss"]]
    for idx in SUBSETS:
        fields = "".join(FIELDS[i] for i in idx) or "constant"
        multiplicities = Counter(tuple(r[i] for i in idx) for r in roster)
        buckets = " ".join(map(str, sorted(multiplicities.values(), reverse=True)))
        base = enumerate_log(roster, idx)
        loss = enumerate_log(roster, idx, True)
        out.append([fields, buckets, *base, *loss[-2:]])
    return out


def sweep():
    rows = [["number_of_distinct_logs", "schedules_for_D", "schedules_for_SD",
             "schedules_for_ND", "schedules_for_SN", "schedules_for_SND"]]
    counters = [Counter() for _ in range(5)]
    for labels in product("pq", repeat=len(ROSTER)):
        roster = [(s, n, d) for (s, n, _), d in zip(ROSTER, labels)]
        for counter, fields in zip(counters, ("D", "SD", "ND", "SN", "SND")):
            idx = tuple(FIELDS.index(f) for f in fields)
            counter[enumerate_log(roster, idx)[0]] += 1
    for distinct in sorted(set().union(*counters)):
        rows.append([distinct, *(c[distinct] for c in counters)])
    assert all(sum(c.values()) == 64 for c in counters)
    assert [c[64] for c in counters] == [0, 0, 8, 64, 64]
    return rows


def emit(name, rows, write):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    p = HERE / name
    if write:
        p.write_bytes(buf.getvalue().encode())
    elif p.read_text(encoding="utf-8") != buf.getvalue():
        raise SystemExit("Mismatch in " + name)
    print(name, len(rows)-1, "data rows")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true", help="regenerate CSV files")
    ap.add_argument("--kev", type=Path, help="optional pinned CISA catalog JSON")
    args = ap.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active.")
    if args.kev:
        data = args.kev.read_bytes()
        assert hashlib.sha256(data).hexdigest() == KEV_HASH
        entries = json.loads(data)["vulnerabilities"]
        days = Counter(e["dateAdded"] for e in entries)
        assert [days["2026-12-"+d] for d in ("09", "10", "11")] == [6, 4, 1]
        print("Pinned KEV bytes and three date counts verified.")
    base = summarize(ROSTER)
    variant = summarize(ROSTER + (("A", 1, "q"),))
    assert base[5][2] == base[-1][2] == 64
    assert variant[5][2] == 96 and variant[-1][2] == 128
    emit("roster.csv", [["session", "number", "digest_label"], *ROSTER], args.write)
    emit("complete-and-loss.csv", base, args.write)
    emit("reused-number.csv", variant, args.write)
    emit("schedule-sweep.csv", sweep(), args.write)


if __name__ == "__main__":
    main()
