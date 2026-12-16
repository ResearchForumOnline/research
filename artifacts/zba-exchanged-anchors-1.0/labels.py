"""Exhaustive audit of binary labels, their mirror augmentation and possible repairs."""
from itertools import product
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from verify import compose, mirror, complement, emit


def check(n, t):
    m = mirror(n, t, True)
    every = list(product((0, 1), repeat=n))
    repairs = [w for w in every if w[:2] == (0, 1) and compose(w, m) == complement(w)]
    assert len(repairs) == (2**t if 2*t+2 == n else 0)
    total_delta = consistent = feasible = greatest = unique = 0
    for v in every:
        # Make a literal list of target counts for each input in the pooled data.
        labels = [[0, 0] for _ in range(n)]
        for i, bit in enumerate(v):
            labels[i][bit] += 1
            labels[m[i]][1-bit] += 1
        error = sum(min(c) for c in labels)
        equal = sum(v[i] == v[m[i]] for i in range(2, 2+2*t, 2))
        delta = n-2-2*t + 2*(int(v[0] == v[1]) + equal)
        assert error == delta == sum(v[i] == v[m[i]] for i in range(n))
        total_delta += delta
        consistent += int(delta == 0)
        if not repairs:
            assert delta > 0
            continue
        costs = [sum(a != b for a, b in zip(w, v)) for w in repairs]
        dist = v[0] + 1-v[1] + equal
        assert min(costs) == dist and costs.count(dist) == 2**equal
        unique += int(costs.count(dist) == 1)
        safe = [w for w in repairs if all(a <= b for a, b in zip(w, v))]
        pairs = [v[i]+v[m[i]] for i in range(2, n, 2)]
        assert len(safe) == (2**pairs.count(2) if v[1] and 0 not in pairs else 0)
        feasible += bool(safe)
        if safe:
            top = tuple(max(col) for col in zip(*safe))
            assert (top in safe) == (len(safe) == 1)
            greatest += top in safe
    assert total_delta == 2**n*(n-1-t)
    if repairs:
        assert feasible == 2*3**t and greatest == 2*2**t and unique == 4*2**t
    return (n,t,len(every),consistent,total_delta,len(repairs),unique,feasible,greatest)


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] not in ([], ['--write']):
        raise SystemExit('Run without -O and optionally with --write.')
    rows = [check(n,t) for n in range(4,13) for t in range((n-2)//2+1)]
    emit('labels.csv',[('n','extra_swaps','validators','consistent','conflicts_total',
         'repair_candidates','unique_nearest','deletion_possible','greatest_deletion')]+rows)
    print('Validator cases',sum(r[2] for r in rows),'label checks passed.')
