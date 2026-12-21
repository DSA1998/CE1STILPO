#!/usr/bin/env python3
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
"""Same position, same side to move, several engines (rules: ROADMAP a4).
collect: posjudge.py collect out.jsonl N conc rec.jsonl [...]   (engines from env ENGINES="name=cmd@clock_seconds;...")
fit:     posjudge.py fit out.jsonl A_name judge_name [...]      (regress A on each judge + features, side-to-move view)"""
import sys, os, json, random, subprocess, shlex
from multiprocessing import Pool
import chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evalattr import side_feats, ols, FEAT, VAL

def engines():
    out = []
    for e in os.environ['ENGINES'].split(';'):
        name, rest = e.split('=', 1); cmd, t = rest.rsplit('@', 1); out.append((name, cmd, float(t)))
    return out

class E:
    def __init__(s, cmd):
        s.p = subprocess.Popen(shlex.split(cmd), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        s.send("uci"); s.wait("uciok"); s.send("isready"); s.wait("readyok")
    def send(s, t): s.p.stdin.write(t + "\n"); s.p.stdin.flush()
    def wait(s, pre):
        sc = None
        while True:
            l = s.p.stdout.readline()
            if not l: raise EOFError
            t = l.split()
            for k in range(len(t) - 1):
                if t[k] == 'cp': sc = int(t[k + 1])
                if t[k] == 'mate': n = int(t[k + 1]); sc = 30000 - n if n > 0 else -30000 - n
            if l.startswith(pre): return sc

def work(fens):
    es = [(name, E(cmd), t) for name, cmd, t in engines()]
    out = []
    for f in fens:
        r = {'fen': f}
        for name, e, t in es:
            # same clock for every engine (ice4/4ku have no movetime): each one's own time management picks the time
            e.send(f"position fen {f}"); e.send(f"go wtime {int(t * 1000)} btime {int(t * 1000)}"); r[name] = e.wait("bestmove")
        out.append(r)
    for _, e, _ in es:
        try: e.send("quit"); e.p.wait(timeout=2)
        except Exception: e.p.kill()
    return out

def collect(out, n, conc, paths):
    fens = []
    for p in paths:
        for l in open(p):
            g = json.loads(l); b = chess.Board(g['fen'])
            for m in g['moves']:
                b.push_uci(m)
                if not b.is_check() and not b.is_game_over(): fens.append(b.fen())
    random.seed(1); fens = random.sample(fens, min(n, len(fens)))
    chunks = [fens[i::conc * 4] for i in range(conc * 4)]
    with Pool(conc) as p, open(out, 'w') as fo:
        for res in p.imap_unordered(work, chunks):
            for r in res: fo.write(json.dumps(r) + "\n")
            fo.flush()

def fit(path, a, judges):
    R = [json.loads(l) for l in open(path)]
    for j in judges:
        Y = []; X = []
        for r in R:
            if r.get(a) is None or r.get(j) is None or abs(r[a]) >= 600 or abs(r[j]) >= 600: continue
            b = chess.Board(r['fen']); c = b.turn
            fa, fo = side_feats(b, c), side_feats(b, not c)
            npm = sum(v * len(b.pieces(p, cc)) for p, v in VAL.items() if p != chess.PAWN for cc in (chess.WHITE, chess.BLACK))
            Y.append(r[a]); X.append([r[j]] + [x - y for x, y in zip(fa, fo)] + [npm, 1.0])
        b0, _, r0 = ols(Y, [[x[0], 1.0] for x in X]); bb, se, r1 = ols(Y, X)
        print(f"== {a} on {j}: n={len(Y)}  base R2 {r0:.4f} (a={b0[0]:.3f})  full R2 {r1:.4f}  dR2 {r1 - r0:.4f}")
        for name, bi, si in zip(['J'] + FEAT + ['const'], bb, se):
            t = bi / si if si else 0
            print(f"  {name:12s} b {bi:+9.3f}  se {si:7.3f}  t {t:+6.1f}{'  *' if abs(t) >= 3 and name not in ('J', 'const') else ''}")

if __name__ == '__main__':
    if sys.argv[1] == 'collect': collect(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:])
    else: fit(sys.argv[2], sys.argv[3], sys.argv[4:])
