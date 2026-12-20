#!/usr/bin/env python3
"""Attribute A's eval disagreement with the opponent (judge) to simple features (rules: ROADMAP a2).
usage: evalattr.py rec.jsonl [more.jsonl ...]   (one regression per file = per judge)
Pairs: S_i = A's score at its move i, J_{i+1} = judge's score of the position after that move (A's side).
Model: S = a*J + sum b_k f_k + c ; features are A-minus-opponent differences of the position after A's move."""
import sys, json, math, chess

VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9}
FEAT = ['material', 'passed', 'isolated', 'doubled', 'bishop_pair', 'shelter', 'mobility', 'phase']

def side_feats(b, c):
    P = b.pieces(chess.PAWN, c); E = b.pieces(chess.PAWN, not c)
    files = [chess.square_file(s) for s in P]
    passed = 0
    for s in P:
        f, r = chess.square_file(s), chess.square_rank(s)
        ahead = [e for e in E if abs(chess.square_file(e) - f) <= 1 and (chess.square_rank(e) > r if c else chess.square_rank(e) < r)]
        passed += not ahead
    isolated = sum(1 for f in files if (f - 1) not in files and (f + 1) not in files)
    doubled = len(files) - len(set(files))
    k = b.king(c); kf, kr = chess.square_file(k), chess.square_rank(k)
    shelter = sum(1 for s in P if abs(chess.square_file(s) - kf) <= 1 and 1 <= (chess.square_rank(s) - kr) * (1 if c else -1) <= 2)
    bb = b.copy(stack=False); bb.turn = c
    mob = sum(1 for m in bb.pseudo_legal_moves if b.piece_type_at(m.from_square) != chess.PAWN)
    mat = sum(v * len(b.pieces(p, c)) for p, v in VAL.items())
    return [mat, passed, isolated, doubled, int(len(b.pieces(chess.BISHOP, c)) >= 2), shelter, mob]

def rows(path):
    for l in open(path):
        g = json.loads(l); b = chess.Board(g['fen']); rec = g['rec']
        a = chess.WHITE if g['a_white'] else chess.BLACK
        for i, m in enumerate(g['moves']):
            b.push_uci(m)
            if not rec[i][0] or i + 1 >= len(rec) or rec[i][1] is None or rec[i + 1][1] is None: continue
            S, J = rec[i][1], -rec[i + 1][1]
            if abs(S) >= 600 or abs(J) >= 600 or b.is_game_over(): continue
            fa, fo = side_feats(b, a), side_feats(b, not a)
            npm = sum(v * len(b.pieces(p, c)) for p, v in VAL.items() if p != chess.PAWN for c in (chess.WHITE, chess.BLACK))
            yield S, [J] + [x - y for x, y in zip(fa, fo)] + [npm, 1.0]

def ols(Y, X):
    p = len(X[0]); A = [[sum(x[i] * x[j] for x in X) for j in range(p)] for i in range(p)]
    v = [sum(x[i] * y for x, y in zip(X, Y)) for i in range(p)]
    M = [A[i][:] + [float(i == j) for j in range(p)] for i in range(p)]  # Gauss-Jordan inverse
    for c in range(p):
        r = max(range(c, p), key=lambda r: abs(M[r][c])); M[c], M[r] = M[r], M[c]
        piv = M[c][c]; M[c] = [z / piv for z in M[c]]
        for r in range(p):
            if r != c and M[r][c]: f = M[r][c]; M[r] = [z - f * w for z, w in zip(M[r], M[c])]
    inv = [row[p:] for row in M]
    beta = [sum(inv[i][j] * v[j] for j in range(p)) for i in range(p)]
    res = [y - sum(bi * xi for bi, xi in zip(beta, x)) for x, y in zip(X, Y)]
    n = len(Y); rss = sum(r * r for r in res); my = sum(Y) / n; tss = sum((y - my) ** 2 for y in Y)
    s2 = rss / (n - p); se = [math.sqrt(s2 * inv[i][i]) for i in range(p)]
    return beta, se, 1 - rss / tss

def main(paths):
    for path in paths:
        R = list(rows(path)); Y = [r[0] for r in R]; X = [r[1] for r in R]
        b0, _, r0 = ols(Y, [[x[0], 1.0] for x in X])
        b, se, r1 = ols(Y, X)
        print(f"== {path}: n={len(Y)}  base R2 {r0:.4f} (a={b0[0]:.3f})  full R2 {r1:.4f}  dR2 {r1 - r0:.4f}")
        for name, bi, si in zip(['J'] + FEAT + ['const'], b, se):
            t = bi / si if si else 0
            print(f"  {name:12s} b {bi:+9.3f}  se {si:7.3f}  t {t:+6.1f}{'  *' if abs(t) >= 3 and name not in ('J', 'const') else ''}")

if __name__ == '__main__':
    main(sys.argv[1:])
