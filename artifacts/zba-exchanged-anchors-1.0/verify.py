"""Verify endpoint sets by explicit closure and by the orbit formula.
Python 3.11+, standard library. Run without -O. No network or randomness.
"""
from collections import Counter, deque
from itertools import product
from pathlib import Path
import csv, io, sys
ROOT = Path(__file__).resolve().parent


def compose(a, b):
    return tuple(a[i] for i in b)


def closure(n, generators):
    """Explore every word by breadth-first search, merging equal functions."""
    one = tuple(range(n))
    seen = {one}
    todo = deque([one])
    while todo:
        a = todo.popleft()
        for gen in generators:
            b = compose(gen, a)
            if b not in seen:
                seen.add(b)
                todo.append(b)
    return seen


def mirror(n, swaps, flip):
    m = list(range(n))
    if flip:
        m[0], m[1] = 1, 0
    for j in range(2, 2+2*swaps, 2):
        m[j], m[j+1] = m[j+1], m[j]
    return tuple(m)


def complement(x):
    return tuple(1-i for i in x)


def orbit_prediction(group, v):
    assert any(g[:2]==(1,0) for g in group)
    assert all(set(g[:2])=={0,1} for g in group)
    orbit = {compose(v,g) for g in group}
    other = {complement(u) for u in orbit}
    assert not (orbit & other) or orbit == other
    result = group | orbit | other
    if v[0] == v[1]:
        result.update({(0,)*len(v), (1,)*len(v)})
    return result


def predictions(n, k, flip):
    """k includes both anchors' orbits. In the flip case they form one orbit."""
    h = 2**(n-2)
    if not flip:
        j = 2**(k-2)
        return Counter({3:j+2,4:h+2*j-2,5:2*(h-j),6:h-j})
    anti = 2**k if 2*k==n else 0
    return Counter({4:anti+2,6:2*h-anti+2**k-2,8:2*h-2**k})


def involutions():
    rows = [('n','anchor_action','other_swaps','orbits','validators','size_3','size_4','size_5','size_6','size_8','idempotent','commuting')]
    for n in range(4,14):
        for flip in [False, True]:
            for t in range(0 if flip else 1,(n-2)//2+1):
                m = mirror(n,t,flip)
                group = {tuple(range(n)),m}
                k = n-t-int(flip)
                counts = Counter()
                idem = commute = 0
                for v in product((0,1),repeat=n):
                    actual = closure(n,[m,v])
                    counts[len(actual)]+=1
                    is_idem = compose(v,v)==v
                    commutes = compose(v,m)==compose(m,v)
                    commute += commutes
                    idem += is_idem
                    if flip:
                        assert actual == orbit_prediction(group,v)
                        assert commutes == (compose(v,m)==complement(v))
                        assert len(actual)!=8 or not is_idem
                        if commutes:
                            assert len(actual)==4
                            assert (0,)*n not in actual
                    else:
                        assert actual==group|{v,compose(v,m),compose(v,v),compose(compose(v,v),m)}
                assert sum(counts.values())==2**n
                assert counts==predictions(n,k,flip)
                assert idem==2**(n-2)+2
                if flip:assert commute==(2**k if 2*k==n else 0)
                else:assert commute==2**k
                rows.append((n,'exchanged' if flip else 'fixed',t,k,2**n,*(counts[x] for x in [3,4,5,6,8]),idem,commute))
    return rows


def groups():
    """The two anchors flip while the remaining states rotate or reflect."""
    rows=[('n','generators','group_order','validators','min_size','max_size','distinct_sizes','self_complementary_orbits_by_validator')]
    for n in range(5,11):
        step=(1,0)+tuple(range(3,n))+(2,)
        reverse=(0,1)+tuple(range(n-1,1,-1))
        plain=(0,1)+tuple(range(3,n))+(2,)
        for name, gens in [('coupled',[step]),('separate',[plain,mirror(n,0,True)]),('reflected',[step,reverse])]:
            group=closure(n,gens)
            sizes=Counter()
            comp=0
            for v in product((0,1),repeat=n):
                actual=closure(n,gens+[v])
                assert orbit_prediction(group,v)==actual
                comp+=any(compose(v,g)==complement(v)for g in group)
                sizes[len(actual)]+=1
            rows.append((n,name,len(group),2**n,min(sizes),max(sizes),' '.join(map(str,sorted(sizes))),comp))
    return rows


def emit(name,rows):
    f=io.StringIO()
    csv.writer(f,lineterminator='\n').writerows(rows)
    p=ROOT/name
    data=f.getvalue().encode()
    if sys.argv[1:]==['--write']:p.write_bytes(data)
    assert p.read_bytes()==data,name
    print(name,len(rows)-1)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--write']):
        raise SystemExit('Run Python with assertions enabled, optionally with --write.')
    rows=involutions()
    emit('mirrors.csv',rows)
    for mode in ('fixed','exchanged'):
        print(mode,[sum(r[j] for r in rows[1:] if r[1]==mode)for j in range(4,12)])
    big=groups()
    emit('groups.csv',big)
    print('Group configurations',sum(row[3] for row in big[1:]))
    m,r=(1,0,3,2),(0,0,0,1)
    witness=sorted(closure(4,[m,r]))
    assert len(witness)==8
    emit('witness.csv',[('image_0','image_1','image_2','image_3')]+witness)
    print('All closure and counting checks passed.')
