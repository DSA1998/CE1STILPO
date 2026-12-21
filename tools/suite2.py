# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# Modern test suites at fixed node budget with solve-time analysis (BT-style).
# usage: suite2.py engine nodes [workers] [suites]
# per suite: solved/total, "BT" score = mean over positions of log2(nodes until the right move was found and kept)
import sys, subprocess, chess, math
from multiprocessing import Pool
eng, N = sys.argv[1], int(sys.argv[2]); W = int(sys.argv[3]) if len(sys.argv) > 3 else 4
D = '/tmp/claude-0/s/046845785300/arasan/tests/'
SUITES = (sys.argv[4] if len(sys.argv) > 4 else 'arasan2026,bt2630,ecmgcp,iq4,eet,pet').split(',')
def load():
    items = []
    for su in SUITES:
        for l in open(D + su + '.epd', errors='ignore'):
            l = l.strip()
            if ' bm ' not in l and ' am ' not in l: continue
            b = chess.Board()
            try: ops = b.set_epd(l)
            except Exception: continue
            good = {m.uci() for m in ops.get('bm', [])}; bad = {m.uci() for m in ops.get('am', [])}
            items.append((su, b.fen(), good, bad))
    return items
def ok(mv, good, bad): return mv in good if good else mv not in bad
def run(chunk):
    p = subprocess.Popen([eng], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    res = []
    for su, fen, good, bad in chunk:
        p.stdin.write(f"position fen {fen}\ngo nodes {N}\n"); p.stdin.flush()
        it = []
        while True:
            l = p.stdout.readline()
            if l.startswith('info nodes'): t = l.split(); it.append((int(t[2]), t[4]))
            if l.startswith('bestmove'): mv = l.split()[1]; break
        solved = ok(mv, good, bad); found = N
        if solved:
            for nodes, m in reversed(it):
                if not ok(m, good, bad): break
                found = nodes
        res.append((su, solved, max(found, 1)))
    p.stdin.write("quit\n"); p.stdin.flush(); p.wait()
    return res
if __name__ == '__main__':
    items = load(); chunks = [items[i::W] for i in range(W)]
    with Pool(W) as pool: out = sum(pool.map(run, chunks), [])
    tot_s = 0; tot_n = 0; tot_bt = 0.0
    for su in SUITES:
        r = [x for x in out if x[0] == su]
        s = sum(x[1] for x in r); bt = sum(math.log2(x[2] if x[1] else N * 2) for x in r) / len(r)
        print(f"{su:11s} {s:3d}/{len(r):3d}  bt {bt:.2f}")
        tot_s += s; tot_n += len(r); tot_bt += bt * len(r)
    print(f"TOTAL       {tot_s:3d}/{tot_n:3d}  bt {tot_bt / tot_n:.3f}")
