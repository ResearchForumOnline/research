"""QKE product fibres. Python 3.11+, standard library. No network.
Run python verify.py to check the tables. --write reproduces them locally.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb, gcd, lcm, prod
from pathlib import Path
import csv, io, sys
from array import array
ROOT = Path(__file__).resolve().parent


def phi(n):
    table = list(range(n + 1))
    for p in range(2, n + 1):
        if table[p] == p:
            for j in range(p, n + 1, p):
                table[j] -= table[j] // p
    return table


def pair_sum(bounds):
    """Non-cubic boxes are allowed. Dimensions include Q."""
    p = phi(min(bounds))
    return sum(p[t] * prod(n // t for n in bounds) for t in range(2, len(p)))


def direct(bounds):
    counts = Counter(tuple(a * b for b in rest)
                     for a, *rest in product(*(range(1, n + 1) for n in bounds)))
    return Counter(counts.values())


def directions(d, n):
    """Primitive d-vectors by maximum, using divisor subtraction."""
    a = [0] + [k**d - (k - 1)**d for k in range(1, n + 1)]
    for k in range(1, n + 1):
        for j in range(2*k, n + 1, k):
            a[j] -= a[k]
    groups = Counter()
    for k in range(1, n + 1):
        groups[n // k] += a[k]
    assert sum(h * v for h, v in groups.items()) == n**d
    return groups


def grouped(n, ds):
    """Reuse rectangular multiplication tables across the requested dimensions."""
    weights = {d: directions(d, n) for d in ds}
    result = {d: Counter() for d in ds}
    for cap in sorted(weights[ds[0]]):
        assert cap < 65536
        cells = array('H', [0]) * (n * cap + 1)
        for k in range(1, cap + 1):
            for j in range(k, n * k + 1, k):
                cells[j] += 1
        block = Counter(cells)
        del block[0]
        for size, count in block.items():
            for d in ds:
                result[d][size] += weights[d][cap] * count
    return result


def summary(hist):
    points = sum(k * c for k, c in hist.items())
    paired = sum(comb(k, 2) * c for k, c in hist.items())
    return points, sum(hist.values()), hist[1], points-hist[1], paired, max(hist)


def events(g, cap):
    """Run through candidate alternative factors in descending cutoff order."""
    for s in range(cap, 0, -1):
        if s != g:
            yield s // gcd(g, s), F(min(g, s), g)


def union(g, cap, n=None):
    """Count a union of divisible initial intervals. n=None gives its limit / n."""
    excluded = {1: 1}
    answer = F(0)
    for a, cutoff in events(g, cap):
        delta = Counter()
        for m, coeff in excluded.items():
            z = lcm(m, a)
            answer += coeff * (cutoff/z if n is None else (n * cutoff)//z)
            delta[z] -= coeff
        for m, v in delta.items():
            excluded[m] = excluded.get(m, 0) + v
            if excluded[m] == 0:
                del excluded[m]
        if not excluded:
            break
    return answer


def ratios(n, d):
    energy = Counter(F(a, b) for a in range(1, n+1) for b in range(1, n+1))
    return (sum(v**(d+1) for v in energy.values()) - n**(d+1)) // 2


def outward(x, up, places=6):
    unit = 10**places
    z = -((-x*unit)//1) if up else (x*unit)//1
    return f'{z//unit}.{z%unit:0{places}d}'


def limit_table(last=24):
    h = {L: sum(union(g, L) for g in range(1, L+1)) for L in range(1, last+1)}
    assert h[1] == 0 and h[2] == 1 and all(0 <= y <= L for L,y in h.items())
    # Exact lower and upper integral bounds for zeta(d), no floating-point claims.
    rows = []
    for d in (2, 3, 4, 5, 8):
        K = 512
        partial = sum(F(1, i**d) for i in range(1, K+1))
        zhi = partial + F(1, (d-1)*K**(d-1))
        for cut in [4, 8, 12, 16, last]:
            wt = lambda L: F(1,L**d) - F(1,(L+1)**d)
            lower = sum(wt(L)*h[L] for L in range(1,cut+1))/zhi
            upper = 1-sum(wt(L)*(L-h[L]) for L in range(1,cut+1))/zhi
            assert 0 <= lower <= upper <= 1
            rows.append((d, cut, outward(lower,False),outward(upper,True)))
    return h, rows


def check_small():
    direct_tests = 0
    for d, mx in [(2, 28), (3, 12), (4, 7), (5, 5), (6, 4)]:
        for n in range(1, mx+1):
            hist = direct([n]*(d+1))
            assert hist == grouped(n,[d])[d]
            p = summary(hist)[4]
            assert p == pair_sum([n]*(d+1)) == ratios(n,d)
            assert p == sum(gcd(*t)-1 for t in product(range(1,n+1), repeat=d+1))
            direct_tests += 1
    for box in [(2,7,9),(9,11,13),(3,9,15,21),(2,3,4,5,6),(5,4,7,2,5,3)]:
        assert summary(direct(box))[4] == pair_sum(box)
    for L in range(1,25):
        for n in (1,5,10,23,60,127):
            table = Counter(i*j for i in range(1,n+1) for j in range(1,L+1))
            for g in range(1,L+1):
                assert union(g,L,n) == sum(table[q*g]>1 for q in range(1,n+1))
    print('Full direct histograms:', direct_tests, 'Unequal boxes: 5. Individual union checks: 1800.')


def emit(name, rows):
    buf = io.StringIO()
    csv.writer(buf,lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    path = ROOT/name
    if sys.argv[1:] == ['--write']:
        path.write_bytes(data)
    assert path.read_bytes() == data, name
    print(name, len(rows)-1)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([], ['--write']):
        raise SystemExit('Run Python with assertions enabled, optionally with --write.')
    check_small()
    grids = [('d','n','settings','outputs','singletons','ambiguous_settings','pairs','largest_fibre')]
    histogram = [('d','n','multiplicity','fibres')]
    for n in (8,16,32,64,128,256,512,1024,2048):
        for d, hist in grouped(n, [2,3,4,5,8]).items():
            row = summary(hist)
            assert row[0]==n**(d+1) and row[4]==pair_sum([n]*(d+1))
            assert 2*(n//2)**(d+1)-(n//4)**(d+1)<=row[3]<=2*row[4]
            grids.append((d,n,*row))
            histogram.extend((d,n,k,v) for k,v in sorted(hist.items()))
    h, bounds = limit_table()
    emit('grids.csv', grids)
    emit('fibres.csv', histogram)
    emit('limits.csv', [('d','cutoff','lower_rounded_down','upper_rounded_up')]+bounds)
    emit('blocks.csv',[('cap','limiting_ambiguous_rows_per_n')]+list(h.items()))
    print('All arithmetic checks passed.')
