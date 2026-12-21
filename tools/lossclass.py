#!/usr/bin/env python3
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
"""Classify A's lost games from a match.py REC file (rules: ROADMAP a1).
usage: lossclass.py rec.jsonl [more.jsonl ...]
Judge J = opponent's score turned to A's side (one per opponent move)."""
import sys, json, chess
from collections import Counter

MAT = {chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9}

def phase(fen, moves, ply):
    b = chess.Board(fen)
    for m in moves[:ply]: b.push_uci(m)
    if b.fullmove_number <= 30: return 'opening'
    npm = sum(v * len(b.pieces(p, c)) for p, v in MAT.items() for c in (chess.WHITE, chess.BLACK))
    return 'endgame' if npm <= 26 else 'middlegame'

def classify(g):
    rec = g['rec']
    J = [(i, -r[1]) for i, r in enumerate(rec) if not r[0] and r[1] is not None]
    S = {i: r[1] for i, r in enumerate(rec) if r[0] and r[1] is not None}
    if g['why'] == 'time': return {'kind': 'time'}
    k = None
    for t in range(len(J)):
        if all(j <= -150 for _, j in J[t:]): k = t; break
    if k is None: return {'kind': 'unclassified'}
    ply = J[k][0]
    drop = J[k - 1][1] - J[k][1] if k > 0 else None
    s = S.get(ply - 1)
    return {'kind': 'collapse', 'phase': phase(g['fen'], g['moves'], ply),
            'speed': 'sudden' if drop is not None and drop >= 150 else ('start' if drop is None else 'gradual'),
            'seen': 'unseen' if s is not None and s >= J[k][1] + 150 else 'seen'}

def main(paths):
    for path in paths:
        G = [json.loads(l) for l in open(path)]
        W = sum(g['sa'] == 1 for g in G); L = sum(g['sa'] == 0 for g in G); D = len(G) - W - L
        print(f"== {path}: {len(G)} games  +{W} ={D} -{L}")
        lost = [classify(g) for g in G if g['sa'] == 0]
        kinds = Counter(c['kind'] for c in lost)
        col = [c for c in lost if c['kind'] == 'collapse']
        pct = lambda n: f"{n} ({100 * n / max(L, 1):.0f}%)"
        print("  lost by kind:", {k: pct(v) for k, v in kinds.items()})
        for key in ('phase', 'speed', 'seen'):
            print(f"  {key}:", {k: pct(v) for k, v in Counter(c[key] for c in col).items()})
        hs = sum(c['phase'] == 'middlegame' and c['speed'] == 'sudden' and c['seen'] == 'unseen' for c in col)
        he = sum(c['speed'] == 'gradual' and c['seen'] == 'seen' for c in col)
        heg = sum(c['phase'] == 'endgame' for c in col)
        missed = sum(g['sa'] < 1 and any(not r[0] and r[1] is not None and -r[1] >= 200 for r in g['rec']) for g in G)
        print(f"  H-S  middlegame+sudden+unseen: {pct(hs)}")
        print(f"  H-E  gradual+seen:             {pct(he)}")
        print(f"  H-EG endgame collapse:         {pct(heg)}   missed wins (J>=+200, not won): {missed} (vs lost {L})")
        print(f"  H-TM time losses:              {pct(kinds.get('time', 0))}")
        da = [r[2] for g in G for r in g['rec'] if r[0] and r[2]]; do = [r[2] for g in G for r in g['rec'] if not r[0] and r[2]]
        print(f"  mean depth A {sum(da) / max(len(da), 1):.1f}  opponent {sum(do) / max(len(do), 1):.1f}")

if __name__ == '__main__':
    main(sys.argv[1:])
