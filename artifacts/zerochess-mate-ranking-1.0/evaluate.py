"""Exhaustive three-piece mate-in-one test. Python 3.12 and chess 1.11.2.
Pass an unmodified, hash-pinned ZeroChess analysis.py as the source argument.
"""
import argparse
import csv
import hashlib
import io
import sys
from collections import Counter
from enum import Enum
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

import chess
import geometry

ROOT = Path(__file__).resolve().parent
PIN = "54c9c039a4cc5079d13e0530745fcaec6aedf73955621f614dd7a40cb2a8780b"


class Side(str, Enum):
    white = "white"
    black = "black"


def load_ranker(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise SystemExit("Source hash mismatch. Use the exact raw file in README.md.")
    # Only the audited constant declarations and four scoring functions.
    # No imports, web service, database, game client or engine are launched.
    lines = raw.decode("utf8").splitlines()
    picked = [(33, 40), (42, 60), (77, 78), (150, 155), (158, 176), (179, 217)]
    body = "\n\n".join("\n".join(lines[a-1:b]) for a, b in picked)
    ns = dict(chess=chess, ColorName=Side)
    exec(compile(body, "pinned_zerochess_scoring", "exec"), ns)
    return ns["score_candidate_moves"]


def transform(square, mode):
    x, y = square & 7, square >> 3
    if mode & 1:
        x = 7-x
    if mode & 2:
        y = 7-y
    if mode & 4:
        x, y = y, x
    return x + 8*y


MAPS = [tuple(transform(s, i) for s in range(64)) for i in range(8)]
REPS = [s for s in range(64) if min(m[s] for m in MAPS) == s]


def position(piece, key, turn, fullmove=30):
    board = chess.Board(None)
    for square, kind, color in zip(key, (6, 6, piece), (False, True, True)):
        board.set_piece_at(square, chess.Piece(kind, color))
    board.turn = turn
    board.fullmove_number = fullmove
    return board


def find_roots(piece):
    """Reverse quiet moves from mates, then expand all 8 board symmetries."""
    roots, finals = set(), set()
    for k, w, r in product(REPS, range(64), range(64)):
        if k == w or w == r or k == r or chess.square_distance(k, w) <= 1:
            continue
        board = position(piece, (k, w, r), False)
        if not board.is_valid() or not board.is_checkmate():
            continue
        finals.update((m[k], m[w], m[r]) for m in MAPS)
        for sq in (w, r):
            for prev in board.attacks(sq):
                if board.piece_at(prev) is not None:
                    continue
                key = (k, prev, r) if sq == w else (k, w, prev)
                start = position(piece, key, True)
                if not start.is_valid():
                    continue
                assert start.is_legal(chess.Move(prev, sq))
                roots.update(tuple(m[x] for x in key) for m in MAPS)
    return roots, finals


def forward(piece):
    """Independent search direction. Slow, optional, no reverse-move logic."""
    result = set()
    for k, w, r in product(REPS, range(64), range(64)):
        if len({k, w, r}) != 3:
            continue
        board = position(piece, (k, w, r), True)
        if not board.is_valid():
            continue
        for move in board.legal_moves:
            if not board.gives_check(move):
                continue
            board.push(move)
            mate = board.is_checkmate()
            board.pop()
            if mate:
                result.update((m[k], m[w], m[r]) for m in MAPS)
                break
    return result


def inspect(board, ranked):
    legal = set(board.legal_moves)
    assert len(ranked) == len(legal) and set(mv for mv, _, _ in ranked) == legal
    placement = geometry.decode(board.fen())
    heavy = "Q" if "Q" in placement else "R"
    expected = dict(geometry.legal_moves(placement["k"], placement["K"],
                                         heavy, placement[heavy]))
    assert set(expected) == {m.uci() for m in legal}
    scores, mates, checks = [], [], []
    for mv, note, score in ranked:
        board.push(mv)
        mates.append(board.is_checkmate())
        assert mates[-1] == expected[mv.uci()]
        checks.append(board.is_check())
        board.pop()
        scores.append(score)
    assert any(mates) and scores == sorted(scores, reverse=True)
    best = scores[mates.index(True)]
    higher = sum(s > best for s in scores)
    same = sum(s == best for s in scores)
    hit = sum(s == best and m for s, m in zip(scores, mates))
    stable = mates.index(True)+1
    early, late = higher+1, higher+same-hit+1
    assert early <= stable <= late
    # Deprioritizing non-checking moves, with tied scores kept in source order.
    check_only = [m for c, m in zip(checks, mates) if c].index(True)+1
    priority = sorted(range(len(scores)), key=lambda j: mates[j], reverse=True)
    assert mates[priority[0]]
    return (stable, early, late, same, hit, check_only, len(ranked), sum(mates),
            ranked[0][0].uci(), ranked[stable-1][0].uci(), scores[0]-best)


def emit(name, rows, write):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    f = ROOT/name
    if write:
        f.write_bytes(buf.getvalue().encode())
    elif f.read_text(encoding="utf8") != buf.getvalue():
        raise SystemExit("Mismatch in "+name)
    print(name, len(rows)-1, "rows", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--forward", action="store_true")
    ap.add_argument("--positions", type=Path, help="optional new CSV of all roots")
    args = ap.parse_args()
    if not __debug__ or chess.__version__ != "1.11.2":
        sys.exit("Run without -O and with chess==1.11.2")
    rank = load_ranker(args.source)
    rows = [["material", "final_mates", "roots", "orbits", "moves", "mating_moves",
             "top_k", "source_hits", "guaranteed", "possible", "random_tie_expected",
             "checks_first", "mate_first", "file_pairs", "discordant_pairs", "max_rank"]]
    hist = [["material", "first_mate_rank", "positions"]]
    headers = ["material", "fen", "rank", "best_rank", "worst_rank", "tie_size",
               "mates_in_tie", "checks_first_rank", "moves", "mates", "first_move",
               "first_mate", "score_gap"]
    examples, positions = [headers], [headers]
    for piece, name in [(chess.ROOK, "KRK"), (chess.QUEEN, "KQK")]:
        keys, finals = find_roots(piece)
        if args.forward:
            assert forward(piece) == keys
            print(name, "forward and reverse sets match", flush=True)
        bykey = {}
        orbits = set()
        for key in sorted(keys):
            board = position(piece, key, True)
            assert board.is_valid()
            vals = inspect(board, rank(board, Side.white))
            bykey[key] = vals
            orbits.add(min(tuple(m[x] for x in key) for m in MAPS))
            positions.append([name, board.fen(), *vals[:-1], f"{vals[-1]:.8f}"])
        assert keys and len(keys) % 2 == 0
        v = list(bykey.values())
        for k in (1, 3):
            flips = 0
            witness = None
            expectation = Fraction()
            for key, a in bykey.items():
                flip = tuple(MAPS[1][x] for x in key)
                b = bykey[flip]
                assert a[1:5] == b[1:5]
                if (a[0] <= k) != (b[0] <= k):
                    flips += 1
                    if witness is None:
                        witness = key, flip
                slots = min(a[3], max(0, k-a[1]+1))
                expectation += 1 - Fraction(comb(a[3]-a[4], slots), comb(a[3], slots))
            assert flips % 2 == 0
            if witness:
                for key in witness:
                    a = bykey[key]
                    examples.append([name, position(piece, key, True).fen(),
                                     *a[:-1], f"{a[-1]:.8f}"])
            rows.append([name, len(finals), len(keys), len(orbits),
                         sum(a[6] for a in v), sum(a[7] for a in v), k,
                         sum(a[0] <= k for a in v), sum(a[2] <= k for a in v),
                         sum(a[1] <= k for a in v), str(expectation),
                         sum(a[5] <= k for a in v), len(keys), len(keys)//2,
                         flips//2, max(a[0] for a in v)])
        hist.extend([name, r, count] for r, count in sorted(Counter(a[0] for a in v).items()))
        worst = max((p for p in positions if p[0] == name), key=lambda p:p[2])
        examples.append(worst)
        print(name, rows[-2:], flush=True)
    emit("results.csv", rows, args.write)
    emit("ranks.csv", hist, args.write)
    emit("examples.csv", examples, args.write)
    if args.positions:
        with args.positions.open("x", newline="", encoding="utf8") as f:
            csv.writer(f, lineterminator="\n").writerows(positions)


if __name__ == "__main__":
    main()
