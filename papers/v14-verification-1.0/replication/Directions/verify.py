"""Reconstruct the V14 direction study using Python 3.10+ and no packages.

Default is offline. The optional --sources switch compares the original CSVs
in memory after solving. None of the author's programs are read or executed.
"""
import argparse
import csv
import hashlib
import io
import itertools
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = "5805a98281fc492232395ab63c72a6cff6e299db"
BASE = f"https://raw.githubusercontent.com/ResearchForumOnline/research/{COMMIT}/papers/"
DIGEST = {
    "vocabulary.csv": "e5bda52fe368cf3579694f290421a22ef775982057bf29dffbf7f0ae5c74f6d7",
    "kernel.csv": "726e399938ace874700d816dee9b99241bb2323cad13015b8562bdb9c6ad7e59",
    "assignments.csv": "a92a6d04b2b8bbbcb786fbe8c456d2cf5032a6ffddce727a18ba3ab90ece8c41",
    "witnesses.csv": "69490c08e27ea9cd21eecb0ca5754656a66e27eded2aef96613481af765857e5",
}
R = range(32)
PAIRS = tuple(itertools.product(R, repeat=2))
TWO = lambda s: itertools.combinations(s, 2)


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def read_input():
    data = (HERE / "v14.csv").read_text(encoding="ascii")
    require(hashlib.sha256(data.encode("ascii")).hexdigest() ==
            "465c8bf03c3e8e858eed13b18953f37dbd16d30f43544142be83d5783b6a2ee7",
            "Unexpected v14.csv contents")
    rows = list(csv.DictReader(io.StringIO(data)))
    require([int(x["i"]) for x in rows] == list(R), "Payload numbering")
    p = [(int(x["a"]), int(x["b"])) for x in rows]
    w = [int(x["word"], 2) for x in rows]
    require(set(p) == set(itertools.product(range(6), repeat=2)) -
            {(i, i) for i in range(4)}, "Ordered symbol pairs")
    require(len(set(w)) == 32 and all(v.bit_count() == 7 for v in w), "Words")
    require(min((w[i] ^ w[j]).bit_count() for i, j in TWO(R)) == 6, "Distance")
    for i in R:
        require(w[i] ^ w[31-i] == 0x3ffc and
                p[31-i] == tuple(x ^ 1 for x in p[i]), "Mirror")
    return p, w


P, W = read_input()
D = {(i, j): W[i] ^ W[j] for i, j in PAIRS}
# For each feasible observation, keep the write end for every possible start.
OBS = defaultdict(dict)
for (i, j), mask in D.items():
    OBS[mask][i] = j
require(sum(map(len, OBS.values())) == 1024, "Nonunique write end")


def matchings(s):
    if not s:
        yield ()
        return
    for b in s[1:]:
        for m in matchings([c for c in s[1:] if c != b]):
            yield ((s[0], b),) + m


def name(m):
    return " ".join(f"{a}-{b}" for a, b in m)


def kernel(first, second):
    # Signed coordinate vectors for each matching, embedded in separate slots.
    def vector(m, a):
        return tuple(int(a == u) - int(a == v) for u, v in m)
    f = [vector(first, a) + vector(second, b) for a, b in P]
    k = {(i, j): sum(x*y for x, y in zip(f[i], f[j])) for i, j in PAIRS}
    return k, f


def conflicts(k):
    g = [set() for _ in R]
    for ends in OBS.values():
        for i, j in TWO(ends):
            if k[i, ends[i]] != k[j, ends[j]]:
                g[i].add(j)
                g[j].add(i)
    return g


def clique(g):
    # A largest clique either includes a pivot or contains a non-neighbor
    # of the pivot. Otherwise the pivot would extend it.
    best = ()

    def visit(sub, available):
        nonlocal best
        if len(sub) > len(best):
            best = sub
        if len(sub) + len(available) <= len(best):
            return
        pivot = max(available, key=lambda i: (len(available & g[i]), -i))
        for v in sorted(available - g[pivot]):
            visit(sub + (v,), available & g[v])
            available.remove(v)

    visit((), set(range(len(g))))
    return tuple(sorted(best))


def partition(g, c):
    """Complete a partition into as many independent sets as clique vertices."""
    classes = [{v} for v in c]

    def fill(left):
        if not left:
            return True
        options = {v: [s for s in classes if not g[v] & s] for v in left}
        v = min(left, key=lambda j: (len(options[j]), -len(g[j]), j))
        for s in options[v]:
            s.add(v)
            if fill(left - {v}):
                return True
            s.remove(v)
        return False

    require(fill(set(R) - set(c)), "No matching upper certificate found")
    return [next(t for t, s in enumerate(classes) if i in s) for i in R]


def certify(k, c, tag=None):
    # Check lower and upper witnesses directly, independent of graph search.
    require(len(set(c)) == len(c) and set(c) <= set(R), "Invalid vertices")
    for a, b in TWO(c):
        for u in R:
            target = W[b] ^ D[a, u]
            if target in W and k[a, u] != k[b, W.index(target)]:
                break
        else:
            raise ValueError(f"No witness for {a}, {b}")
    if tag is not None:
        require(len(tag) == 32 and len(set(tag)) == len(c), "Alphabet")
        answers = {}
        for i, j in PAIRS:
            key = D[i, j], tag[i]
            require(answers.setdefault(key, k[i, j]) == k[i, j], "Tag collision")
        return len(answers)


def projection(g):
    # A successful mask must intersect the difference of every conflicting pair.
    diffs = sorted({D[i, j] for i in R for j in g[i]})
    for n in range(15):
        choices = [sum(1 << b for b in pos)
                   for pos in itertools.combinations(range(14), n)]
        valid = [m for m in choices if all(m & d for d in diffs)]
        if valid:
            return n, sorted(valid)
    raise ValueError("Full word failed")


def feature(k, f):
    hist = defaultdict(Counter)
    for i, j in PAIRS:
        hist[f(i, j)][k[i, j]] += 1
    exact = sum(max(h.values()) for h in hist.values())
    loss = sum(min(sum(n*abs(v-y) for v, n in h.items()) for y in h)
               for h in hist.values())
    return len(hist), sum(len(h) > 1 for h in hist.values()), exact, loss


def tag(w):
    # The second component uses integer addition, so it takes values 0, 1, 2.
    a, b, c, d = ((w >> k) & 1 for k in (0, 10, 11, 12))
    return b ^ c, a + (c ^ d)


def parity(w):
    a, b, c, d = ((w >> k) & 1 for k in (0, 2, 5, 9))
    return a + 2*(b ^ c) + 4*(b ^ d)


def uniqueness(g, t):
    # Mirrors have identical open neighborhoods and are nonadjacent. Thus
    # every maximal independent set contains both members or neither.
    require(all(g[i] == g[31-i] and 31-i not in g[i] for i in R), "Twin rows")
    half = set(range(16))
    maximal = []
    for bits in range(1 << 16):
        s = {i for i in half if bits >> i & 1}
        if any(g[i] & s for i in s):
            continue
        if all(g[i] & s for i in half - s):
            maximal.append(s | {31-i for i in s})
    require(Counter(map(len, maximal)) == {4:22, 6:2, 8:2}, "Independent sets")
    anchors = (0, 4, 7, 8, 12, 15)
    choices = [[s for s in maximal if v in s] for v in anchors]
    require([len(a) for a in choices] == [3]*6, "Anchor choices")
    covers = [parts for parts in itertools.product(*choices) if set.union(*parts) == set(R)]
    require(len(covers) == 1 and sum(map(len, covers[0])) == 32, "Unique cover")
    for v, s in zip(anchors, covers[0]):
        require(s == {i for i in R if t[i] == t[v]}, "Partition mismatch")
    return [(v, " ".join(map(str, sorted(s))), int(s in covers[0]))
            for v, sets in zip(anchors, choices) for s in sets]


def symmetry_proof(k, t):
    h = (0, 0x1717, 0x28eb, 0x3ffc)
    reps = set()
    exceptions = []
    mixed = 0
    for i in R:
        r, s = t[i]
        require(W[i] ^ W[i ^ 8] == h[1] and k[i, i ^ 8] == 0,
                "Second translation")
        require(t[i ^ 8] == (1-r, 2-s) and t[31-i] == t[i], "Label symmetry")
    for i, j in TWO(range(8)):
        reps.add(min(D[i, j] ^ z for z in h))
        for e in (0, 8):
            a, b, c, d = i, j ^ e, i ^ 8, j ^ e ^ 8
            require(D[a,b] == D[c,d], "Parallel masks")
            mixed += k[a,b] != k[c,d]
            if {t[a], t[b]} & {t[c], t[d]}:
                require(k[a,b] == k[c,d], "Ambiguous label")
                exceptions.append((a,b,c,d,k[a,b]))
    require(len(reps) == 28 and 0 not in reps, "Distinct coset sums")
    require(mixed == 37 and len(exceptions) == 8, "Reduced case counts")
    return exceptions


def standard(k, f, g, masks):
    gram = [[sum(x*y for x, y in zip(a, b)) for b in zip(*f)] for a in zip(*f)]
    require(gram == [[(10, 10, 12, 10, 10, 12)[i] if i == j else
                      -2 if abs(i-j) == 3 and i % 3 < 2 else 0
                      for j in range(6)] for i in range(6)], "Gram blocks")
    require(Counter(k.values()) == {-2: 32, -1: 224, 0: 512, 1: 224, 2: 32},
            "Score frequencies")
    require(all(k[i, 31-j] == -k[i, j] for i, j in PAIRS), "Negation")
    require(D[0, 1] == D[8, 9] == 0x1274 and (k[0, 1], k[8, 9]) == (1, 0),
            "Introductory example")
    split = Counter(tuple(sorted(Counter(k[i, j] for i, j in e.items()).values()))
                    for e in OBS.values())
    require(split == {(32,): 4, (8,): 38, (4, 4): 74}, "XOR distribution")
    require({d for d, e in OBS.items() if len(e) == 32} ==
            {0, 0x1717, 0x28eb, 0x3ffc}, "Common masks")
    for i, j in TWO((0, 4, 7)):
        for u, v in ((j, j+8), (j+8, j)):
            require(D[i, u] == D[i+8, v] and k[i, u] != k[i+8, v], "Rectangle")
    t = list(map(tag, W))
    require(certify(k, (0, 8, 4, 12, 7, 15), t) == 408, "Four-bit formula")
    # Test the printed row only after the constructive rule is checked.
    first = [0, 1, 3, 0, 1, 3, 2, 2, 5, 3, 1, 5, 3, 1, 4, 4]
    printed = first + first[::-1]
    require([ (4, 1, 0, 5, 3, 2)[3*x+y] for x, y in t] == printed,
            "Printed labeling differs")
    require(certify(k, (0, 4, 6, 9, 11, 16), printed) == 408, "Printed proof")
    require(Counter(map(parity, W)) == {i: 4 for i in range(8)}, "Parity values")
    tests = [
        ("constant", lambda i,j: 0, (1,1,512,576)),
        ("payload weight of XOR", lambda i,j: (i^j).bit_count(), (6,4,576,448)),
        ("word weight of XOR", lambda i,j: D[i,j].bit_count(), (5,2,576,448)),
        ("both weights", lambda i,j: ((i^j).bit_count(), D[i,j].bit_count()), (12,8,588,448)),
        ("payload XOR", lambda i,j: i^j, (32,26,664,384)),
        ("D", lambda i,j: D[i,j], (116,74,728,320)),
        ("D and first symbol", lambda i,j: (D[i,j], P[i][0]), (640,64,960,72)),
        ("D and second symbol", lambda i,j: (D[i,j], P[i][1]), (640,96,928,96)),
        ("D and six labels", lambda i,j: (D[i,j], t[i]), (408,0,1024,0)),
        ("D and copied bits", lambda i,j: (D[i,j], W[i]&0x225), (896,0,1024,0)),
        ("D and parity bits", lambda i,j: (D[i,j], parity(W[i])), (448,0,1024,0)),
        ("both payloads", lambda i,j: (i,j), (1024,0,1024,0)),
    ]
    summary = []
    for label, fn, expected in tests:
        actual = feature(k, fn)
        require(actual == expected, label)
        summary.append((label,) + actual)

    # Any leaf in an adaptive bit-query tree must consist of nonconflicting rows.
    safe = Counter()
    for depth in range(4):
        for indices in itertools.combinations(range(14), depth):
            m = sum(1 << i for i in indices)
            groups = defaultdict(set)
            for i in R:
                groups[W[i] & m].add(i)
            for group in groups.values():
                if all(not (g[i] & group) for i in group):
                    safe[depth, len(group)] += 1
    require(safe == {(3, 2): 64, (3, 3): 8}, "Short decision-tree leaves")
    # After a fixed four-position projection, merge compatible patterns.
    costs = []
    for m in masks:
        keys = sorted({w & m for w in W})
        index = [keys.index(w & m) for w in W]
        h = [set() for _ in keys]
        for i in R:
            h[index[i]].update(index[j] for j in g[i])
        lower = clique(h)
        require(all(a in h[b] for a, b in TWO(lower)), "Projection clique")
        # Opposite projected patterns share the same label unless more
        # merging is possible via the explicit six-value construction.
        values = [min(x, x ^ (0x3ffc & m)) for x in keys]
        if m == 0x1c01:
            values = list(map(tag, keys))
        if m == 0x1c02:
            # Bit 1 is the complement of bit 0 on all 32 words.
            require(all(w & 3 in (1, 2) for w in W), "Low bits")
            values = [tag(x | (1 - (x >> 1 & 1))) for x in keys]
        require(len(set(values)) == len(lower), "Projected alphabet")
        require(feature(k, lambda i,j: (D[i,j], values[index[i]]))[2] == 1024,
                "Invalid projected tag")
        costs.append((f"{m:04x}", len(keys), len(lower)))
    return printed, summary, costs, symmetry_proof(k, t)


def compare_sources(results, k0, printed):
    def fetch(filename, directory="zmath-directions-1.0"):
        url = BASE + directory + "/" + filename
        with urllib.request.urlopen(url, timeout=25) as stream:
            data = stream.read()
        require(hashlib.sha256(data).hexdigest() == DIGEST[filename], filename)
        return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))

    rows = fetch("vocabulary.csv")
    require(rows == fetch("vocabulary.csv", "quantum-seal-v-1.0"), "Source tables")
    symbols = ["\u22120", "\u2212-0", "0", "+.0", "+0", "++0"]
    require(len(rows) == 32, "Source row count")
    for i, row in enumerate(rows):
        pair = tuple(symbols.index(row[key]) for key in ("phase_1", "phase_2"))
        require((int(row["decimal"]), pair, row["V14"]) ==
                (i, P[i], f"{W[i]:014b}"), "Source row")

    seen = set()
    for row in fetch("kernel.csv"):
        i, j = int(row["i"]), int(row["j"])
        require((i, j) not in seen, "Duplicate kernel row")
        seen.add((i, j))
        require((row["left"], row["right"], int(row["mask"], 16),
                 int(row["distance"]), int(row["tag"]), int(row["parity"]),
                 int(row["score"])) ==
                (f"{W[i]:014b}", f"{W[j]:014b}", D[i,j], D[i,j].bit_count(),
                 printed[i], parity(W[i]), k0[i,j]), "Kernel row")
    require(seen == set(PAIRS), "Kernel coverage")

    seen.clear()
    for row in fetch("witnesses.csv"):
        a, b, u, v = (int(row[x]) for x in ("a", "b", "u", "v"))
        require((a, b) not in seen and D[a, u] == D[b, v] == int(row["mask"], 16)
                and k0[a, u] == int(row["first"]) != int(row["second"]) == k0[b, v],
                "Published witnesses")
        seen.add((a, b))
    require(seen == set(TWO((0, 4, 6, 9, 11, 16))), "Witness coverage")

    seen.clear()
    for row in fetch("assignments.csv"):
        key = row["opposite"]
        require(key not in seen, "Duplicate assignment")
        seen.add(key)
        k, values, masks = results[key]
        require([int(row[x]) for x in ("mirror", "best_xor", "edges", "clique",
                                      "colors", "taps", "number_of_masks")] == values,
                "Assignment statistics")
        c = list(map(int, row["vertices"].split()))
        labels = list(map(int, row["tag"].split()))
        require(len(c) == values[3] and int(row["first_mask"], 16) in masks,
                "Assignment certificate")
        certify(k, c, labels)
    require(seen == set(results), "Matching coverage")


def write_csv(filename, header, data):
    with (HERE / filename).open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", action="store_true", help="verify pinned public CSVs")
    args = parser.parse_args()
    rules = list(matchings(list(range(6))))
    require(len(set(rules)) == 15, "Number of matchings")
    rows, results = [], {}
    for m in rules:
        k, f = kernel(m, m)
        g = conflicts(k)
        c = clique(g)
        labels = partition(g, c)
        certify(k, c, labels)
        minimum, masks = projection(g)
        values = [sum(k[i, 31-i] == -2 for i in R),
                  feature(k, lambda i,j: D[i,j])[2], sum(map(len, g)) // 2,
                  len(c), len(set(labels)), minimum, len(masks)]
        seq = lambda s: " ".join(map(str, s))
        rows.append([name(m)] + values + [seq(c), seq(labels), f"{masks[0]:04x}"])
        results[name(m)] = k, values, masks
        if m == rules[0]:
            k0 = k
            classes = uniqueness(g, list(map(tag, W)))
            printed, summary, costs, exceptions = standard(k, f, g, masks)
    require(Counter(row[4] for row in rows) ==
            {6: 1, 8: 2, 10: 4, 19: 4, 21: 2, 24: 2}, "Alphabet distribution")

    # Optional hypothesis tested as an extension: let the two slots differ.
    # Only a lower bound is claimed for the extra 210 rules.
    extra = []
    for first, second in itertools.permutations(rules, 2):
        k, _ = kernel(first, second)
        g = conflicts(k)
        available, c = set(R), []
        while available and len(c) < 8:
            v = max(available, key=lambda i: (len(g[i] & available), -i))
            c.append(v)
            available &= g[v]
        require(len(c) == 8, "Unequal-slot clique")
        certify(k, c)
        extra.append((name(first), name(second), seq(c)))
    require(len(extra) == 210, "Unequal-slot coverage")

    if args.sources:
        compare_sources(results, k0, printed)
        print("Pinned CSV comparison passed for both vocabularies, all kernel rows,")
        print("the published 15-edge certificate and all matching certificates.")
    write_csv("matchings.csv", "opposites mirror xor_correct edges clique labels "
              "taps optimal_masks vertices coloring one_mask_hex", rows)
    write_csv("anchor_sets.csv", "anchor maximal_independent_set in_unique_cover", classes)
    write_csv("overlaps.csv", "a b c d common_score", exceptions)
    write_csv("features.csv", "observation groups mixed correct absolute_loss", summary)
    write_csv("four_bits.csv", "mask_hex patterns minimum_labels", costs)
    write_csv("different_slots.csv", "first_slot second_slot eight_vertices", extra)
    print("Verified 32 words, 1,024 writes and 15 common matchings.")
    print("Standard rule: 728 correct from XOR alone. Six labels give 1,024.")
    print("A single six-class partition survives all 729 possible covers.")
    print("Four bit reads are necessary even with adaptive access.")
    print("Each of 210 unequal-slot rules has a certified eight-clique.")


if __name__ == "__main__":
    main()
