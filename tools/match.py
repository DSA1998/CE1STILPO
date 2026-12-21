# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
import os
#!/usr/bin/env python3
"""UCI vs UCI match. usage: match.py A B pairs [base inc conc offset]  (A,B: engine command lines)"""
import sys, subprocess, time, chess, math, shlex, random, json
from multiprocessing import Pool
RUN = __name__ in ("__main__", "__mp_main__")  # __mp_main__: Windows spawn workers re-import the script and need the same args
A, B, pairs = (sys.argv[1], sys.argv[2], int(sys.argv[3])) if RUN else ("", "", 0)
base = float(sys.argv[4]) if len(sys.argv) > 4 and RUN else 15; inc = float(sys.argv[5]) if len(sys.argv) > 5 and RUN else 0.15
conc = int(sys.argv[6]) if len(sys.argv) > 6 and RUN else 4; off = int(sys.argv[7]) if len(sys.argv) > 7 and RUN else 0
OPTS = {True: os.environ.get('OPT_A', ''), False: os.environ.get('OPT_B', '')}  # e.g. OPT_A='setoption name Threads value 2'
BOOK = [l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'book.epd')).read().split('\n') if l.strip()]
class E:
    def __init__(s, cmd):
        s.p = subprocess.Popen(shlex.split(cmd), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        s.send("uci"); s.wait("uciok"); s.send("isready"); s.wait("readyok")
    def send(s, t): s.p.stdin.write(t + "\n"); s.p.stdin.flush()
    def wait(s, pre):
        while True:
            l = s.p.stdout.readline()
            if not l: raise EOFError
            if ' score ' in l: s.info = l.split()
            if l.startswith(pre): return l.strip()
    def close(s):
        try: s.send("quit"); s.p.wait(timeout=2)
        except Exception: s.p.kill()
def game(arg):
    gi, a_white = arg
    fen = BOOK[(gi // 2 + off) % len(BOOK)]
    eng = {True: E(A), False: E(B)}  # True = A
    for w, e in eng.items():
        if OPTS[w]: e.send(OPTS[w]); e.send("isready"); e.wait("readyok")
        e.send("ucinewgame")
    b = chess.Board(fen); clk = {chess.WHITE: base, chess.BLACK: base}; res = None; why = ''
    rec = []  # per move: [mover is A, score (cp; mate = +-(30000 - n)) from the mover's side, depth, clock left] (REC=path)
    while True:
        o = b.outcome(claim_draw=True)
        if o: res = o.result(); why = o.termination.name; break
        if b.ply() > 500: res = '1/2-1/2'; why = 'maxply'; break
        e = eng[(b.turn == chess.WHITE) == a_white]
        e.send(f"position fen {fen} moves " + " ".join(m.uci() for m in b.move_stack))
        t0 = time.time(); e.info = []
        e.send(f"go wtime {int(clk[chess.WHITE]*1000)} btime {int(clk[chess.BLACK]*1000)} winc {int(inc*1000)} binc {int(inc*1000)}")
        mv = e.wait("bestmove").split()[1]
        clk[b.turn] -= time.time() - t0
        sc = dp = None; t = e.info
        for k in range(len(t) - 1):
            if t[k] == 'depth': dp = int(t[k + 1])
            if t[k] == 'cp': sc = int(t[k + 1])
            if t[k] == 'mate': n = int(t[k + 1]); sc = 30000 - n if n > 0 else -30000 - n
        rec.append([(b.turn == chess.WHITE) == a_white, sc, dp, round(clk[b.turn], 2)])
        if clk[b.turn] < 0: res = '0-1' if b.turn == chess.WHITE else '1-0'; why = 'time'; break
        clk[b.turn] += inc
        try: m = chess.Move.from_uci(mv)
        except Exception: m = None
        if m not in b.legal_moves: res = '0-1' if b.turn == chess.WHITE else '1-0'; why = 'illegal ' + mv; break
        b.push(m)
    for e in eng.values(): e.close()
    sa = {'1-0': 1, '0-1': 0, '1/2-1/2': .5}[res]
    if not a_white: sa = 1 - sa
    return sa, why, res, gi, {'gi': gi, 'a_white': a_white, 'fen': fen, 'moves': [m.uci() for m in b.move_stack], 'rec': rec, 'res': res, 'why': why, 'sa': sa}
if __name__ == '__main__':
    W = D = L = 0; whys = {}
    # JOURNAL=path: append each finished game; a restarted run skips the games already in it
    jf = os.environ.get('JOURNAL'); done = {}
    if jf and os.path.exists(jf):
        for l in open(jf):
            t = l.split()
            if len(t) >= 2: done[int(t[0])] = (float(t[1]), t[2] if len(t) > 2 else '')
    jo = open(jf, 'a') if jf else None
    # REC=path: append one JSON line per finished game (moves, per-move score/depth/clock of the mover)
    ro = open(os.environ['REC'], 'a') if os.environ.get('REC') else None
    def results():
        for gi, (sa, why) in done.items(): yield sa, why, None, gi
        with Pool(conc) as p:
            for r in p.imap_unordered(game, [(i, i % 2 == 0) for i in range(2 * pairs) if i not in done]):
                if jo: jo.write(f"{r[3]} {r[0]} {r[1].replace(' ', '_') or '-'}\n"); jo.flush()
                if ro: ro.write(json.dumps(r[4]) + "\n"); ro.flush()
                yield r[:4]
    if True:
        for k, (sa, why, res, gi) in enumerate(results()):
            if sa == 1: W += 1
            elif sa == 0: L += 1
            else: D += 1
            if why in ('time',) or why.startswith('illegal'): whys[why + ('A' if (sa == 0) else 'B')] = whys.get(why + ('A' if sa == 0 else 'B'), 0) + 1
            n = W + D + L; s = (W + D / 2) / n
            if (k + 1) % 10 == 0 or n == 2 * pairs:
                elo = -400 * math.log10(1 / min(max(s, 1e-3), 1 - 1e-3) - 1)
                sd = math.sqrt((W * (1 - s) ** 2 + L * s ** 2 + D * (.5 - s) ** 2) / n) / math.sqrt(n)
                e2 = 400 / math.log(10) * 2 * sd / (s * (1 - s)) if 0 < s < 1 else 0
                print(f"{n}: +{W} ={D} -{L}  {s*100:.1f}%  elo {elo:+.0f} +-{e2:.0f}  {whys}", flush=True)
            # SPRT="elo0,elo1": stop once the log-likelihood ratio leaves [ln(b/(1-a)), ln((1-b)/a)], a = b = 0.05
            if os.environ.get('SPRT') and 0 < s < 1 and n >= 20:
                e0, e1 = (float(x) for x in os.environ['SPRT'].split(','))
                s0, s1 = (1 / (1 + 10 ** (-x / 400)) for x in (e0, e1))
                var = (W * (1 - s) ** 2 + L * s ** 2 + D * (.5 - s) ** 2) / n
                llr = n * (s1 - s0) * (2 * s - s0 - s1) / (2 * var) if var > 0 else 0
                if abs(llr) >= math.log(19):
                    elo = -400 * math.log10(1 / s - 1)
                    sd = math.sqrt(var / n); e2 = 400 / math.log(10) * 2 * sd / (s * (1 - s))
                    print(f"{n}: +{W} ={D} -{L}  {s*100:.1f}%  elo {elo:+.0f} +-{e2:.0f}  {whys}  SPRT[{e0:g},{e1:g}] {'H1 accepted' if llr > 0 else 'H0 accepted'} llr {llr:.2f}", flush=True)
                    if jo: jo.flush()
                    os._exit(0)
