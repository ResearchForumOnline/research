"""Check the ideal mean squared error crossover on the planned grid.

No hardware outcomes are used. The comparison assumes independent ideal shots.
The closed form averages over an orthogonal pair. An independent component
calculation uses each of the eight actual target angles and applied rotations.
"""
import json
from math import cos, sin, radians, degrees, floor, fsum, isclose, sqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
root = Path(__file__).resolve().parent / 'data'
jobs = json.loads((root / 'plan.json').read_bytes())['jobs']
audit = json.loads((root / 'audit.json').read_bytes())
d = radians(5)
by_setting = {(j['radius'], j['leg']): j['targets'] for j in jobs}
assert len(by_setting) == 40

def direct(i, n):
    # For +/-1 outcomes the variance of a single shot is 1-E[Y]^2.
    nearest, weighted = [], []
    for k in range(8):
        n0, n1, lo, hi = [by_setting[i, leg][k] for leg in ('N0', 'N1', 'L', 'U')]
        t = n0['theta']
        assert n0['applied'] == n1['applied']
        assert all(q['theta'] == t for q in (n1, lo, hi))
        g, l, u = [q['applied'] for q in (n0, lo, hi)]
        a, b = sin(u-t)/sin(u-l), sin(t-l)/sin(u-l)
        assert abs(a*cos(l)+b*cos(u)-cos(t)) < 2e-14
        nearest.append((cos(g)-cos(t))**2 + (1-cos(g)**2)/(2*n))
        weighted.append((a*a*(1-cos(l)**2)+b*b*(1-cos(u)**2))/n)
    return fsum(nearest)/8, fsum(weighted)/8

expected = {0.625: 2368, 1.875: 31}
totals = []
for i in range(10):
    first = by_setting[i, 'N0'][0]
    e = abs(first['theta'] - first['applied'])
    distance = round(degrees(e), 6)
    assert distance in expected
    # Sum is invariant under interchange of the lower and upper endpoints.
    s = (sin(d-e)**2 + sin(e)**2) / sin(d)**2
    bias2 = 2*sin(e/2)**2
    crossover = (2*s-1)/(4*bias2)
    first_win = floor(crossover) + 1
    assert first_win == expected[distance]
    for n in (1, first_win-1, first_win, 100000):
        rn, rb = direct(i, n)
        assert isclose(rn, bias2+1/(4*n), abs_tol=2e-15, rel_tol=1e-12)
        assert isclose(rb, s/(2*n), abs_tol=2e-15, rel_tol=1e-12)
        assert (rb < rn) == (n >= first_win)
    totals.append((rn, rb))
    print(f"Setting {i}   offset {distance:.3f} deg   equality at {crossover:.6f}   first lower MSE at {first_win} shots per job")
for k, method in enumerate(('nearest', 'bracket')):
    value = sqrt(fsum(row[k] for row in totals)/len(totals))
    assert abs(value - audit['root_expected_mse'][method]) < 2e-14
print("All 80 component calculations agree with the angular identity and Table 6.")
