# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# Fast Texel tuner: parallel trace, cached sparse features, optional K fit, Adam with early stop.
# usage: tune6.py tracebin data1,data2 src.cpp iters out.cpp   env: LAM MAXN KFIT=1 THREADS CACHE=1 CACHEDIR
# iters=0 only prints the loss of the source's current weights on the data (use for held-out checks).
import numpy as np, subprocess, sys, re, os, hashlib, random, time, tempfile
import scipy.sparse as sp
from multiprocessing import Pool

def trace(job):
    exe, NP, chunk = job
    inp = ''.join(f"position fen {f}\ntrace\n" for f in chunk) + "quit\n"
    out = subprocess.run([exe], input=inp, capture_output=True, text=True).stdout.split('\n')[:len(chunk)]
    rows, cols, vals = [], [], []
    PH = np.zeros(len(chunk), np.float32); SC = np.ones(len(chunk), np.float32)
    for r, l in enumerate(out):
        t = l.split(); PH[r] = float(t[0])
        for kv in t[1:]:
            i, v = kv.split(':'); i = int(i)
            if i < NP: rows.append(r); cols.append(i); vals.append(float(v))
            elif i == NP or i == 199: SC[r] = float(v)
    return np.array(rows, np.int32), np.array(cols, np.int32), np.array(vals, np.float32), PH, SC

def main():
    exe, data, src, iters, outp = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    LAM = float(os.environ.get('LAM', '0.5')); MAXN = int(os.environ.get('MAXN', '100000000'))
    TH = int(os.environ.get('THREADS', '4'))
    s = open(src).read()
    NP = int(re.search(r'int P\[(\d+)\]', s).group(1))
    t0 = time.time()
    key = hashlib.sha1(open(exe, 'rb').read() + data.encode() + str(MAXN).encode()).hexdigest()[:16]
    cf = os.path.join(os.environ.get('CACHEDIR', tempfile.gettempdir()), f'tune6_cache_{key}.npz')
    if os.path.exists(cf) and os.environ.get('CACHE', '1') == '1':
        z = np.load(cf)
        X = sp.csr_matrix((z['xd'], z['xi'], z['xp']), shape=tuple(z['xs'])); Y, R, PH, SC = z['Y'], z['R'], z['PH'], z['SC']
        print('cache hit', cf)
    else:
        lines = []
        for fn in data.split(','): lines += [l.strip() for l in open(fn) if ';' in l]
        random.seed(1); random.shuffle(lines); lines = lines[:MAXN]
        fens = [l.split(';')[0] for l in lines]
        Y = np.array([float(l.split(';')[1]) for l in lines], np.float32)
        R = np.array([(float(l.split(';')[2]) if l.count(';') > 1 else -1) for l in lines], np.float32)
        R = np.where(R < 0, R, np.where(np.array([f.split()[1] == 'b' for f in fens]), 1 - R, R))
        n = len(fens); cs = (n + TH * 4 - 1) // (TH * 4)
        with Pool(TH) as pool: parts = pool.map(trace, [(exe, NP, fens[i:i + cs]) for i in range(0, n, cs)])
        off = 0; rr, cc, vv, PHs, SCs = [], [], [], [], []
        for r_, c_, v_, ph, sc in parts: rr.append(r_ + off); cc.append(c_); vv.append(v_); PHs.append(ph); SCs.append(sc); off += len(ph)
        X = sp.csr_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(n, NP))
        PH, SC = np.concatenate(PHs), np.concatenate(SCs)
        keep = np.abs(Y) < 2000
        X, Y, PH, R, SC = X[keep], Y[keep], PH[keep], R[keep], SC[keep]
        np.savez(cf, xd=X.data, xi=X.indices, xp=X.indptr, xs=np.array(X.shape), Y=Y, R=R, PH=PH, SC=SC)
    print('positions', len(Y), 'features in %.0fs' % (time.time() - t0), flush=True)

    A = sp.hstack([sp.diags(PH / 24) @ X, sp.diags((24 - PH) / 24 * SC) @ X]).tocsr().astype(np.float32); AT = A.T.tocsr()
    body = re.search(r'int P\[\d+\] = \{(.*?)\};', s, re.S).group(1)
    vals = [(int(a), int(b)) for a, b in re.findall(r'S\(\s*(-?\d+),\s*(-?\d+)\)', body)]
    assert len(vals) == NP, len(vals)
    w = np.array([v[0] for v in vals] + [v[1] for v in vals], np.float32)
    def target(K):
        T = 1 / (1 + np.exp(-K * Y))
        return np.where(R < 0, T, LAM * T + (1 - LAM) * R).astype(np.float32)
    def loss(w, K, T): return float(np.mean((1 / (1 + np.exp(-K * (A @ w))) - T) ** 2))
    K = np.log(10) / 400
    if os.environ.get('KFIT') == '1':  # fit sigmoid scale to the data with the current weights (golden section)
        lo, hi = K / 4, K * 4
        for _ in range(40):
            a, b = lo + (hi - lo) * .382, lo + (hi - lo) * .618
            if loss(w, a, target(a)) < loss(w, b, target(b)): hi = b
            else: lo = a
        K = (lo + hi) / 2
        print('K fitted %.6f (default %.6f, scale %.3f)' % (K, np.log(10) / 400, K / (np.log(10) / 400)))
    T = target(K)
    def save(w):
        wi = np.round(w).astype(int)
        txt = ', '.join(f"S({wi[i]}, {wi[i+NP]})" for i in range(NP))
        open(outp, 'w', newline='\n').write(s.replace('{' + body + '};', '{' + txt + '};'))
    E0 = A @ w; mk = np.abs(Y) < 600
    print('start loss', loss(w, K, T), 'corr %.4f' % np.corrcoef(E0[mk], Y[mk])[0, 1], flush=True)  # corr: scale-free ordering quality
    mask = np.ones_like(w); mask[5] = mask[5 + NP] = 0
    fb = int(os.environ.get('FREEZE_BELOW', '0'))  # FREEZE_BELOW=n: keep P[0..n-1] fixed, fit only the later (new) terms
    mask[:fb] = 0; mask[NP:NP + fb] = 0
    m = np.zeros_like(w); v = np.zeros_like(w); lr = 1.0; prev = 1e9; t0 = time.time()
    for it in range(iters):
        p = 1 / (1 + np.exp(-K * (A @ w)))
        g = (AT @ ((p - T) * p * (1 - p))) * 2 * K / len(Y) * mask
        m = .9 * m + .1 * g; v = .999 * v + .001 * g * g
        w -= lr * (m / (1 - .9 ** (it + 1))) / (np.sqrt(v / (1 - .999 ** (it + 1))) + 1e-12) * mask
        if it % 100 == 0:
            L = loss(w, K, T); print(it, L, '%.1fs' % (time.time() - t0), flush=True); save(w)
            if prev - L < 2e-7 and it > 300: break
            prev = L
    print('end loss', loss(w, K, T))
    if iters: save(w)

if __name__ == '__main__':
    main()
