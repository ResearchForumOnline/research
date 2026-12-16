"""Audit replay and deterministic relabelling with exact product keys.
No model is trained. Optional input is the previous public classes.csv file.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv, io, sys


def audit(n):
    rows = [((q*x,q*y),q) for q,x,y in product(range(1,n+1),repeat=3)]
    # An exact derivative-based reconstruction, using independent rational arithmetic.
    labels = defaultdict(list)
    for (a,b),q in rows:
        f1, f3 = F(a), F(a**3,3)-F(a*a,2)-a*b
        assert (f1, f1*f1/3-f1/2-f3/f1) == (a,b)
        labels[a,b].append(q)
    assert all(len(ls)==len(set(ls)) for ls in labels.values())
    bound = len(labels)
    for selection in (min, max):
        answers = {p:selection(ls) for p,ls in labels.items()}
        assert sum(q == answers[p] for p,q in rows) == bound
    controls = {(q*x,q*y,x):q for q,x,y in product(range(1,n+1),repeat=3)}
    assert len(controls)==len(rows)
    scores = []
    for mode in ('replay','replace'):
        current = rows
        for step in range(5):
            hist = defaultdict(Counter)
            for p,q in current:
                hist[p][q] += 1
            rule = {p:min(c,key=lambda q:(-c[q],q)) for p,c in hist.items()}
            seen = sum(rule[p]==q for p,q in current)
            true = sum(rule[p]==q for p,q in rows)
            assert true == bound
            assert seen == (len(current) if mode=='replace' and step else (step+1)*bound)
            scores.append((n,mode,step,len(current),seen,len(rows),true,len(controls)))
            current = current + rows if mode == 'replay' else [(p,rule[p]) for p,q in current]
    return scores, labels


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    records=[('n','policy','round','current_rows','current_matches','source_rows','source_matches','known_eta_matches')]
    groups = {}
    for n in (4,8,16,32):
        new, groups[n] = audit(n)
        records.extend(new)
    args = sys.argv[1:]
    if args[:1]==['--baseline']:
        with Path(args[1]).open('r',encoding='utf-8-sig',newline='') as f:
            prior = list(csv.DictReader(f))
        assert len(prior)==len(groups[8])
        assert {(int(r['a']),int(r['b'])):list(map(int,r['possible_Q_in_1_to_8'].split())) for r in prior}==groups[8]
        assert all(int(r['multiplicity'])==len(r['possible_Q_in_1_to_8'].split()) for r in prior)
        print('Matched every Q label in',len(prior),'earlier classes.')
        args=args[2:]
    f = io.StringIO()
    csv.writer(f,lineterminator='\n').writerows(records)
    path = Path(__file__).resolve().with_name('labels.csv')
    if args==['--write']:
        path.write_bytes(f.getvalue().encode())
    elif args:
        raise SystemExit('Usage: python labels.py [--baseline FILE] [--write]')
    assert path.read_bytes()==f.getvalue().encode()
    print('Verified',len(records)-1,'label rows with exact reconstruction and a known-factor control.')
