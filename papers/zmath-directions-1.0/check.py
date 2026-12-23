"""Verify the finite certificates directly from the CSV, without a search solver."""
from itertools import combinations,product
from pathlib import Path
from collections import Counter, defaultdict
import csv,json


def check():
    root=Path(__file__).resolve().parent
    def read(name):
        with (root/name).open(encoding='utf8') as f:
            return list(csv.DictReader(f))
    rows=read('vocabulary.csv')
    symbols='−0 −-0 0 +.0 +0 ++0'.split()
    first=[symbols.index(r['phase_1']) for r in rows]
    second=[symbols.index(r['phase_2']) for r in rows]
    labels=list(zip(first,second))
    assert set(labels)==set(product(range(6),repeat=2))-{(k,k) for k in range(4)}
    words=[int(r['V14'],2) for r in rows]
    assert len(set(words))==len(words)==32 and all(0<=x<16384 for x in words)
    code=json.loads((root/'certificate.json').read_text(encoding='utf8'))
    allpairs=list(product(range(32),repeat=2))
    difference={(a,b):words[a]^words[b] for a,b in allpairs}
    seen=set()
    for r in read('assignments.csv'):
        matches=tuple(sorted(tuple(sorted(map(int,p.split('-')))) for p in r['opposite'].split()))
        assert matches not in seen and sorted(x for p in matches for x in p)==list(range(6))
        seen.add(matches)
        def s(x,y):
            return 1 if x==y else -1 if tuple(sorted([x,y])) in matches else 0
        score={(i,j):s(first[i],first[j])+s(second[i],second[j]) for i,j in allpairs}
        def decode(vector):
            assert len(vector)==32
            d={}
            for ij in allpairs:
                key=(difference[ij],vector[ij[0]])
                if d.setdefault(key,score[ij])!=score[ij]:
                    return 0
            return len(d)
        def projection(m):
            return decode([x&m for x in words])
        tags=list(map(int,r['tag'].split()))
        assert decode(tags)
        vertices=list(map(int,r['vertices'].split()))
        assert len(set(vertices))==len(vertices)==len(set(tags))==int(r['clique'])==int(r['colors'])
        graph=set()
        buckets=defaultdict(list)
        for ij in allpairs:
            buckets[difference[ij]].append((ij[0],score[ij]))
        for values in buckets.values():
            for (a,t),(b,u) in combinations(values,2):
                if t!=u:
                    graph.add(tuple(sorted([a,b])))
        assert len(graph)==int(r['edges'])
        assert all(e in graph for e in combinations(sorted(vertices),2))
        assert sum(score[i,31-i]==-2 for i in range(32))==int(r['mirror'])
        best=sum(max(Counter(k for i,k in v).values()) for v in buckets.values())
        assert best==int(r['best_xor'])
        taps=int(r['taps'])
        minimal=[m for m in range(16384) if m.bit_count()<=taps and projection(m)]
        assert all(m.bit_count()==taps for m in minimal)
        assert len(minimal)==int(r['number_of_masks']) and int(r['first_mask'],16) in minimal
        if matches==((0,1),(2,3),(4,5)):
            assert decode(code['tags'])==408 and len(set(code['tags']))==6
            assert decode(code['parity'])==448 and projection(0x225)==896
            assert [f'{m:04x}' for m in minimal]==code['taps']
            assert all(score[int(r['i']),int(r['j'])]==int(r['score']) for r in read('kernel.csv'))
            pairs=set()
            for w in read('witnesses.csv'):
                a,b,u,v=map(int,[w[k] for k in ('a','b','u','v')])
                pairs.add((a,b))
                assert score[a,u]==int(w['first']) and score[b,v]==int(w['second'])
                assert score[a,u]!=score[b,v] and difference[a,u]==difference[b,v]==int(w['mask'],16)
            assert pairs==set(combinations([0,4,6,9,11,16],2))
    assert len(seen)==15
    print('All 15 clique, coloring and projection certificates checked.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
