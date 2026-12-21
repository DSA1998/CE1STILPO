#!/usr/bin/env python3
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# SPSA over UCI spin options. usage: spsa.py engine params.json pairs base inc conc out.json
import sys, json, random, math
sys.argv = sys.argv  # noqa
import match as M
from multiprocessing import Pool
eng, pf, pairs, base, inc, conc, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
P = json.load(open(pf))
th = [float(p[1]) for p in P]
try:
    st = json.load(open(out)); th = st['theta']; k0 = st['k']
except Exception: k0 = 0
R = 0.015
def opts(v): return ''.join(f"setoption name {p[0]} value {int(math.floor(min(max(x, p[2]), p[3]) + 0.5))}\n" for p, x in zip(P, v))
def pair(arg):
    gi, vp, vm = arg
    M.base, M.inc, M.off = base, inc, 0
    s = 0
    for aw in (True, False):
        M.A = eng; M.B = eng
        M.OPTS = {True: opts(vp), False: opts(vm)}
        sa = M.game((gi * 2 + (0 if aw else 1), aw))[0]
        s += sa
    return s - 1, arg
if __name__ == '__main__':
    random.seed(k0 * 7 + 1)
    with Pool(conc) as pool:
        k = k0
        while k < pairs:
            jobs = []
            for j in range(conc):
                d = [random.choice((-1, 1)) for _ in P]
                c = [p[4] for p in P]
                vp = [t + ci * di for t, ci, di in zip(th, c, d)]
                vm = [t - ci * di for t, ci, di in zip(th, c, d)]
                jobs.append((random.randrange(10**6), vp, vm, d))
            for r, (gi, vp, vm) in pool.imap_unordered(pair, [(g, a, b) for g, a, b, _ in jobs]):
                d = next(x[3] for x in jobs if x[0] == gi)
                for i, p in enumerate(P):
                    th[i] = min(max(th[i] + R * p[4] * r * d[i], p[2]), p[3])
                k += 1
            json.dump({'k': k, 'theta': th}, open(out, 'w'))
            if k % 40 < conc: print(k, ' '.join(f"{p[0]}={t:.1f}" for p, t in zip(P, th)), flush=True)
