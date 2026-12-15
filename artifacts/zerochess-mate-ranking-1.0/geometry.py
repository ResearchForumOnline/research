"""Validate recorded mates by square geometry alone. No chess package required."""
import csv
from collections import Counter
from pathlib import Path
import sys

SQUARES = tuple((x, y) for x in range(8) for y in range(8))
NEIGHBORS = {s: {t for t in SQUARES if max(abs(s[0]-t[0]), abs(s[1]-t[1])) == 1}
             for s in SQUARES}
FILES = "abcdefgh"


def uci(square):
    return FILES[square[0]] + str(square[1]+1)


def rays(piece, start, stops):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (dx, dy) == (0, 0) or (piece == "R" and dx and dy):
                continue
            x, y = start
            while True:
                x, y = x+dx, y+dy
                if not (0 <= x < 8 and 0 <= y < 8) or (x, y) in stops:
                    break
                yield (x, y)


def mate(black, white, piece, major):
    # The lone king is checked only by the major piece. Remove the old
    # black square when checking flight squares, including beyond that square.
    attacked = set(rays(piece, major, {white}))
    if black not in attacked:
        return False
    # Capturing an undefended major piece also counts as an escape.
    return NEIGHBORS[black] <= (attacked | NEIGHBORS[white])


def decode(fen):
    placement, *rest = fen.split()
    assert rest == ["w", "-", "-", "0", "30"]
    result = {}
    for y, rank in enumerate(reversed(placement.split("/"))):
        x = 0
        for char in rank:
            if char.isdigit():
                x += int(char)
            else:
                assert char not in result
                result[char] = (x, y)
                x += 1
        assert x == 8
    return result


def legal_moves(b, w, piece, a):
    assert b not in NEIGHBORS[w] and b not in set(rays(piece, a, {w}))
    for t in NEIGHBORS[w] - NEIGHBORS[b] - {a, b}:
        yield uci(w) + uci(t), mate(b, t, piece, a)
    for t in rays(piece, a, {b, w}):
        yield uci(a) + uci(t), mate(b, w, piece, t)


def check(path):
    assert len(SQUARES) == 64
    seen = set()
    counts = Counter()
    with path.open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            assert row["fen"] not in seen
            seen.add(row["fen"])
            pos = decode(row["fen"])
            piece = row["material"][1]
            assert set(pos) == {"k", "K", piece}
            moves = dict(legal_moves(pos["k"], pos["K"], piece, pos[piece]))
            assert len(moves) == int(row["moves"])
            assert sum(moves.values()) == int(row["mates"])
            assert moves[row["first_mate"]]
            assert moves[row["first_move"]] == (int(row["rank"]) == 1)
            counts.update(positions=1, moves=len(moves), mates=sum(moves.values()))
    assert counts == dict(positions=3960, moves=93856, mates=5448)
    print(dict(counts))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    check(Path(sys.argv[1]))
