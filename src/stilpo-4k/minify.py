#!/usr/bin/env python3
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
"""Minify Stilpo source: #ifdef blocks, drop comments, rename identifiers, squeeze whitespace.
#ifdef X ... #else ... #endif keeps only the text after #else, unless X is given on the command line
(usage: minify.py stilpo.cpp [MACRO ...], e.g. TCEC for the Stilpo-tcec 4K build); nesting allowed."""
import re, sys, collections
src = open(sys.argv[1], encoding="latin1").read()
# resolve #ifdef ... #endif blocks (see docstring)
DEFS = set(sys.argv[2:])
out, st = [], []  # st: (parent active, this branch active, macro defined); nesting allowed
for ln in src.split('\n'):
    w = ln.strip().split(' ')
    k = w[0]
    on = all(a for _, a, _ in st)
    if k == '#ifdef': st.append((on, on and w[1] in DEFS, w[1] in DEFS))
    elif k == '#else': st[-1] = (st[-1][0], st[-1][0] and not st[-1][2], st[-1][2])
    elif k == '#endif': st.pop()
    elif on: out.append(ln)
assert not st
src = '\n'.join(out)
# pack the eval parameter table into a raw byte string decoded at startup
pm = re.search(r'int P\[(\d+)\] = \{(.*?)\};', src, re.S)
if pm:
    n = int(pm.group(1)); vals = []
    for t in re.findall(r'S\(\s*(-?\d+),\s*(-?\d+)\)|(?<![\w(])(-?\d+)(?![\w)])', pm.group(2)):
        vals += [int(t[0]), int(t[1])] if t[0] != '' else [int(t[2]), 0]
    assert len(vals) == 2 * n
    bs = []
    for i, v in enumerate(vals):
        q = round(v / (9 if i < 12 else 4 if i < 204 else 2))
        q = max(-127, min(127, q))
        while (q & 255) in (0, 10, 13, 34, 92, 63): q += 1 if q < 0 else -1
        bs.append(chr(q & 255))
    bs = bs[0::2] + bs[1::2]  # all mg bytes, then all eg bytes: compresses 5 B better than interleaved pairs
    src = src.replace(pm.group(0), 'int P[%d];' % n)
    src = src.replace('int main() {', 'int main() {\n    for (int i = 0; i < %d; i++) P[i] = (PD[i] + PD[i + %d] * 65536) * (i < 6 ? 9 : i < 102 ? 4 : 2);' % (n, n), 1)
    src = re.sub(r'#define S\(a, b\)[^\n]*\n', '', src)
    src = src.replace('int P[%d];' % n, 'int P[%d];\nconst char* PD = "%s";' % (n, ''.join(bs).replace('\\', '\\\\')), 1)
src = re.sub(r'//[^\n]*', '', src)
src = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
KEEP = set('''alignas auto bool break case char const constexpr continue default do double else enum extern false float for if inline int long namespace operator return short signed sizeof static struct switch true typedef unsigned using void while
std bits stdc include define main thread_local volatile jthread thread hardware_concurrency calloc free __builtin_prefetch
abs swap max min clamp log fill memset popcount bit_floor countr_zero countl_zero byteswap max_element getline istream istringstream string cout cin endl isdigit islower tolower
chrono duration_cast milliseconds steady_clock now time_since_epoch count vector begin end find npos function uint64_t int16_t uint8_t
'''.split())
tok_re = re.compile(r'''(?P<pp>\#[^\n]*)|(?P<str>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?P<id>[A-Za-z_]\w*)|(?P<num>0[xX][0-9a-fA-F]+[uUlL]*|\d+\.?\d*(?:[eE][-+]?\d+)?(?:ms\b|[uUlL]*))|(?P<op>::|<<=|>>=|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^!~<>=?:;,.(){}\[\]])|(?P<ws>\s+)''')
toks = []
pos = 0
while pos < len(src):
    m = tok_re.match(src, pos)
    if not m: raise SystemExit('cannot tokenize at: ' + src[pos:pos+40])
    pos = m.end()
    k = m.lastgroup
    if k == 'ws': continue
    toks.append((k, m.group()))
# identifiers to rename
cnt = collections.Counter(v for k, v in toks if k == 'id' and v not in KEEP)
names = []
alpha = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
for c in alpha: names.append(c)
for c in alpha:
    for d in alpha + '0123456789_': names.append(c + d)
names = [n for n in names if n not in KEEP]
ren = {v: names[i] for i, (v, _) in enumerate(cnt.most_common())}
def emit(ren):
    out = []
    prev = ''
    for k, v in toks:
        if k == 'pp':
            # #define macro bodies: rename identifiers inside
            if v.startswith('#define'):
                body = re.sub(r'[A-Za-z_]\w*', lambda m: ren.get(m.group(), m.group()), v[7:])
                body = re.sub(r'\s+', ' ', body).strip()
                body = re.sub(r'\s*([-+*/%&|^!~<>=?:;,(){}\[\]])\s*', r'\1', body)
                # keep the space between macro name+params and body
                mm = re.match(r'(\w+\([^)]*\))(.*)', body)
                v = '#define ' + (mm.group(1) + ' ' + mm.group(2) if mm else body)
            else:
                v = re.sub(r'\s+', '', v)
            if out and out[-1] != '\n': out.append('\n')
            out.append(v); out.append('\n'); prev = '\n'; continue
        if k == 'id': v = ren.get(v, v)
        if (prev and (prev[-1].isalnum() or prev[-1] == '_')) and (v[0].isalnum() or v[0] == '_'): out.append(' ')
        elif prev and prev[-1] in '+-&|<>' and v[0] == prev[-1]: out.append(' ')
        out.append(v); prev = v
    return (''.join(out).strip() + '\n').encode('latin1')
# hill-climb the name assignment for the best lzma size (deterministic)
import lzma, random, os
def csize(b):
    return len(lzma.compress(b, format=lzma.FORMAT_ALONE, filters=[{'id': lzma.FILTER_LZMA1, 'preset': 9 | lzma.PRESET_EXTREME, 'lc': 0, 'lp': 0, 'pb': 0, 'dict_size': 1 << 16}]))
# start from the saved name map (names.txt next to this script), if any
mapf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'names.txt')
if os.path.exists(mapf):
    saved = dict(l.split() for l in open(mapf) if l.strip())
    used = set()
    for v in ren:
        if v in saved and saved[v] in names and saved[v] not in used: ren[v] = saved[v]; used.add(saved[v])
        else: ren[v] = None
    free = [n for n in names if n not in used]
    for v in ren:
        if ren[v] is None: ren[v] = free.pop(0)
iters = int(os.environ.get('NAMEOPT', '0'))
if iters:
    rng = random.Random(int(os.environ.get('NAMESEED', '1')))
    temp = float(os.environ.get('NAMET', '0'))  # >0: annealing, accept a worse swap with prob exp(-d/T), T falls linearly
    cur = None
    ids = list(ren)
    pool = names[:max(len(ids), 80)]
    best = cur = csize(emit(ren))
    bestren = dict(ren)
    for it in range(iters):
        i = rng.randrange(len(ids))
        old = ren[ids[i]]
        nn = pool[rng.randrange(len(pool))]
        owner = next((x for x in ids if ren[x] == nn), None)
        ren[ids[i]] = nn
        if owner: ren[owner] = old
        sz = csize(emit(ren))
        t = temp * (1 - it / iters)
        if sz <= cur or t > 0 and rng.random() < 2.718 ** ((cur - sz) / t):
            cur = sz
            if sz < best or sz == best: best = sz; bestren = dict(ren)
        else:
            ren[ids[i]] = old
            if owner: ren[owner] = nn
    ren = bestren
    sys.stderr.write('nameopt %d\n' % best)
    open(mapf, 'w').write(''.join('%s %s\n' % kv for kv in sorted(ren.items())))
sys.stdout.buffer.write(emit(ren))
raise SystemExit
out = []
prev = ''
def wordy(s): return s and (s[-1].isalnum() or s[-1] == '_')
for k, v in toks:
    if k == 'pp':
        # #define macro bodies: rename identifiers inside
        if v.startswith('#define'):
            body = re.sub(r'[A-Za-z_]\w*', lambda m: ren.get(m.group(), m.group()), v[7:])
            body = re.sub(r'\s+', ' ', body).strip()
            body = re.sub(r'\s*([-+*/%&|^!~<>=?:;,(){}\[\]])\s*', r'\1', body)
            # keep the space between macro name+params and body
            mm = re.match(r'(\w+\([^)]*\))(.*)', body)
            v = '#define ' + (mm.group(1) + ' ' + mm.group(2) if mm else body)
        else:
            v = re.sub(r'\s+', '', v).replace('#include', '#include')
        if out and out[-1] != '\n': out.append('\n')
        out.append(v); out.append('\n'); prev = '\n'; continue
    if k == 'id': v = ren.get(v, v)
    if wordy(prev) and (v[0].isalnum() or v[0] == '_'): out.append(' ')
    elif prev and prev[-1] in '+-&|<>' and v[0] == prev[-1]: out.append(' ')
    out.append(v); prev = v
sys.stdout.buffer.write((''.join(out).strip() + '\n').encode('latin1'))
