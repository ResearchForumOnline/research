"""SpectraMind fold audit. Python 3.12 standard library. Does not output row text."""
import argparse
from collections import Counter, defaultdict
from bisect import bisect_right
import csv
from hashlib import sha256
import io
import math
from pathlib import Path
import sys
from unicodedata import normalize, unidata_version
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
REV = "129934c1f31e67dd006de034d285bef8b2077cff"
BASE = "https://huggingface.co/datasets/shafire/SpectraMind/resolve/" + REV + "/"
BANDS = ("1-15", "16-63", "64-255", "256+")
K = 10


def canonical(s):
    return " ".join(normalize("NFC", s).split())


def band(length):
    return BANDS[(length >= 16) + (length >= 64) + (length >= 256)]


def hash_fold(key):
    return int.from_bytes(sha256(key.encode()).digest()[:8], "big") % K


def source(folder, fetch):
    if fetch:
        folder.mkdir(parents=True, exist_ok=True)
    with (HERE/"inputs.csv").open(encoding="utf8", newline="") as f:
        items = list(csv.DictReader(f))
    assert len(items) == K
    for number, item in enumerate(items, 1):
        name = item["file"]
        assert name == f"Spectramind_split_{number}_fixed.csv"
        path = folder/name
        if not path.exists() and fetch:
            with urlopen(BASE+name, timeout=150) as response:
                data = response.read(int(item["bytes"])+1)
            assert sha256(data).hexdigest() == item["sha256"]
            with path.open("xb") as f:
                f.write(data)
        data = path.read_bytes()
        assert len(data) == int(item["bytes"])
        assert sha256(data).hexdigest() == item["sha256"], name
        yield number, data


def assign_groups(freq):
    """Greedy allocation, decreasing multiplicity, deterministic tie order."""
    loads = [0]*K
    out = {}
    for key in sorted(freq, key=lambda k: (-freq[k], sha256(k.encode()).digest(), k)):
        j = min(range(K), key=lambda i:loads[i])
        out[key] = j
        loads[j] += freq[key]
    return out


def balance(load, freq):
    """Exchange whole groups of equal multiplicity. Preserve row counts."""
    counts = [0]*K
    for s, j in load.items():
        counts[j] += len(s)*freq[s]
    q, r = divmod(sum(counts), K)
    target = [q + (j < r) for j in range(K)]
    swaps = Counter()
    for m in (2, 1):
        pools = [defaultdict(list) for _ in range(K)]
        for s, j in load.items():
            if freq[s] == m:
                pools[j][len(s)].append(s)
        while counts != target:
            diff = [a-b for a, b in zip(counts, target)]
            hi, lo = max(range(K), key=diff.__getitem__), min(range(K), key=diff.__getitem__)
            cap = min(diff[hi], -diff[lo]) // m
            if cap == 0:
                break
            large = sorted(pools[hi])
            best = (0, 0, 0)
            for small in pools[lo]:
                index = bisect_right(large, small+cap)-1
                if index >= 0:
                    big = large[index]
                    best = max(best, (big-small, big, small))
            delta, big, small = best
            if not delta:
                break
            for j, length, to in [(hi, big, lo), (lo, small, hi)]:
                value = pools[j][length].pop()
                if not pools[j][length]:
                    del pools[j][length]
                load[value] = to
                pools[to][length].append(value)
            counts[hi] -= m*delta
            counts[lo] += m*delta
            swaps[m] += 1
    return swaps, counts


def summary(records, which, match, splits, bands, folds):
    # A key is exposed iff it occurs in at least two different folds.
    # Each row of such a key sees at least one other copy outside its own fold.
    seen, shared = {}, set()
    for r in records:
        group = r[match]
        if seen.setdefault(group, r[which]) != r[which]:
            shared.add(group)
    a = [[0, 0, 0, 0] for _ in range(K)]
    b = {k:[0, 0, 0, 0] for k in BANDS}
    for r in records:
        tag = r[match] in shared
        length = r[2]
        for q in (a[r[which]], b[band(length)]):
            q[0] += 1
            q[1] += tag
            q[2] += length
            if tag:
                q[3] += length
    name = ("file", "row_hash", "raw_group", "normalized_group", "balanced")[which-3]
    level = ("raw", "normalized")[match]
    total, exposed, chars, char_hits = map(sum, zip(*a))
    assert [total, exposed, chars, char_hits] == list(map(sum, zip(*b.values())))
    sizes = [v[0] for v in a]
    splits.append([name, level, len(seen), len(shared), total, exposed, chars, char_hits,
                   min(sizes), max(sizes)])
    for i, values in enumerate(a, 1):
        folds.append([name, level, i, *values])
    for k, values in b.items():
        bands.append([name, level, k, *values])
    return exposed


def emit(filename, rows, write):
    data = io.StringIO()
    csv.writer(data, lineterminator="\n").writerows(rows)
    path = HERE/filename
    if write:
        path.write_bytes(data.getvalue().encode())
    elif data.getvalue() != path.read_text(encoding="utf8"):
        raise SystemExit("Mismatch in " + filename)
    print(filename, len(rows)-1, "rows")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path, help="directory with the ten named CSV files")
    ap.add_argument("--fetch", action="store_true", help="fetch missing pinned inputs")
    ap.add_argument("--write", action="store_true", help="replace aggregate result tables")
    ap.add_argument("--map", type=Path, help="new local CSV for assigning nonblank input rows")
    args = ap.parse_args()
    if not __debug__ or unidata_version != "15.0.0":
        sys.exit("Use CPython 3.12 with Unicode 15.0.0, without -O")
    csv.field_size_limit(20_000_000)
    assert canonical(" e\u0301\ntext ") == canonical("\u00e9 text")
    assert canonical("Aa") != canonical("aa")
    sources = [["file", "rows", "equal_columns", "blank", "nonblank", "distinct_raw",
                "distinct_normalized"]]
    raw, norm = {}, {}
    records = []
    coords = []
    for number, data in source(args.folder, args.fetch):
        rd = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        assert next(rd) == ["Content", "text"]
        blank = equal = count = 0
        reals, forms = set(), set()
        for index, pair in enumerate(rd, 1):
            assert len(pair) == 2
            s = pair[1]
            count += 1
            equal += pair[0] == s
            c = canonical(s)
            if not c:
                blank += 1
                continue
            x = raw.setdefault(s, len(raw))
            y = norm.setdefault(c, len(norm))
            reals.add(x)
            forms.add(y)
            records.append([x, y, len(c), number-1, hash_fold(f"{number}:{index}")])
            if args.map:
                coords.append((number, index))
        sources.append([number, count, equal, blank, count-blank, len(reals), len(forms)])
    assert len(records) == sum(r[4] for r in sources[1:])
    multiplicity = [["key", "multiplicity", "groups"]]
    for idx, lookup in enumerate((raw, norm)):
        freq = Counter(r[idx] for r in records)
        load = assign_groups({k:freq[i] for k, i in lookup.items()})
        byid = {i:load[k] for k, i in lookup.items()}
        for r in records:
            r.append(byid[r[idx]])
        for m, n in sorted(Counter(freq.values()).items()):
            multiplicity.append([("raw","normalized")[idx], m, n])
        theory = math.fsum(m*(1-math.pow(0.1, m-1)) for m in freq.values())
        print(("raw", "normalized")[idx], "expected exposed rows under iid", round(theory, 3))
    swaps, counts = balance(load, {k:freq[i] for k, i in norm.items()})
    print("Swaps by multiplicity", sorted(swaps.items()), counts)
    byid = {i:load[k] for k, i in norm.items()}
    for r in records:
        r.append(byid[r[1]])
    cols = ["rows", "overlap_rows", "characters", "overlap_characters"]
    splits = [["assignment", "match", "keys", "shared_keys", *cols, "min_fold", "max_fold"]]
    bands = [["assignment", "match", "length", *cols]]
    folds = [["assignment", "match", "fold", *cols]]
    for which in range(3, 8):
        a, b = (summary(records, which, level, splits, bands, folds) for level in (0, 1))
        assert a <= b
        if which == 5:
            assert a == 0
        if which >= 6:
            assert b == 0
    assert [row[5] for row in folds[-K:]] == counts
    assert [row[3] for row in folds[-K:]] == [row[3] for row in folds[-3*K:-2*K]]
    if args.map:
        with args.map.open("x", encoding="utf8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["file_number", "data_record", "fold"])
            writer.writerows([*coord, rec[-1]+1] for coord, rec in zip(coords, records))
    for name, table in [("files", sources), ("overlap", splits), ("lengths", bands),
                        ("folds", folds), ("multiplicity", multiplicity)]:
        emit(name+".csv", table, args.write)


if __name__ == "__main__":
    main()
