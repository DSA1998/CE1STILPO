# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# make an SPSA-tunable build of the 4K source: mktun.py in.cpp out.cpp
# exposes 18 search/time constants as UCI options (names match spsa*_params.json); defaults = values in the source
# apply mode: mktun.py in.cpp out.cpp params.json spsa_state.json -> plain source with the tuned constants written in
import re, sys, json
s = open(sys.argv[1]).read()
NAMES = ["rfp", "razor", "nmpb", "nmpd", "fut", "qsd", "lmp", "lmrb", "lmrm", "lmrh", "lmrc", "lmrk", "asp", "chc", "chd", "tsoft", "thard", "rfpd"]
if len(sys.argv) > 4:
    P = json.load(open(sys.argv[3])); th = json.load(open(sys.argv[4]))['theta']
    tuned = {p[0]: int(round(min(max(x, p[2]), p[3]))) for p, x in zip(P, th)}
R = [(r'depth < (6) && ev - (45) \* depth', 'depth < tp[17] && ev - tp[0] * depth', (17, 0)),
     (r'depth - (6) - depth / 5 - min\(\(ev - beta\) / (220), 3\)', 'depth - tp[2] - depth / 5 - min((ev - beta) / tp[3], 3)', (2, 3)),
     (r'ev \+ (103) \* depth \+ VAL\[cap\] < alpha', 'ev + tp[4] * depth + VAL[cap] < alpha', (4,)),
     (r'ev \+ VAL\[cap\] \+ (166) < alpha', 'ev + VAL[cap] + tp[5] < alpha', (5,)),
     (r'legal > (6) \+ depth \* depth', 'legal > tp[6] + depth * depth', (6,)),
     (r'int\((736) \+ log\(depth\) \* log\(legal\) \* (485)\)', 'int(tp[7] + log(depth) * log(legal) * tp[8])', (7, 8)),
     (r'hist\[mv & 4095\] / (8) - ct\[pm\[ply \+ 1\]\] / (16)', 'hist[mv & 4095] / tp[9] - ct[pm[ply + 1]] / tp[10]', (9, 10)),
     (r'inCheck\(c\)\) \* (834)', 'inCheck(c)) * tp[11]', (11,)),
     (r'int delta = (21)', 'int delta = tp[12]', (12,)),
     (r'clamp\(best - se, -(77), 77\)', 'clamp(best - se, -tp[13], tp[13])', (13,)),
     (r'min\(depth \* depth \+ 2, 62\) / (582)', 'min(depth * depth + 2, 62) / tp[14]', (14,)),
     (r'hardT = t / (4) \+ inc, mt = t / (36) \+ inc / 2', 'hardT = t / tp[16] + inc, mt = t / tp[15] + inc / 2', (16, 15))]
tp = [0] * 18
for pat, rep, idx in R:
    m = list(re.finditer(pat, s)); assert len(m) == 1, pat  # razor (tp[1]) was removed 12-20; its option is now inert
    for k, g in zip(idx, m[0].groups()): tp[k] = int(g)
    if len(sys.argv) > 4:  # apply mode: write numbers (untuned names keep their source value)
        rep = re.sub(r'tp\[(\d+)\]', lambda q: str(tuned.get(NAMES[int(q.group(1))], tp[int(q.group(1))])), rep)
    s = s[:m[0].start()] + rep + s[m[0].end():]
if len(sys.argv) > 4:
    open(sys.argv[2], 'w').write(s); print(tuned); sys.exit()
N = '"rfp","razor","nmpb","nmpd","fut","qsd","lmp","lmrb","lmrm","lmrh","lmrc","lmrk","asp","chc","chd","tsoft","thard","rfpd"'
s = s.replace('int VAL[7]', 'int tp[] = {%s};\nint VAL[7]' % ','.join(map(str, tp)), 1)
a = '        else if (tok == "setoption") {'
assert s.count(a) == 1
s = s.replace(a, '        else if (tok == "setoption" && line.find("Threads") == string::npos) { string nm, x; int v; in >> x >> nm >> x >> v; const char* N[] = {%s}; for (int i = 0; i < 18; i++) if (nm == N[i]) tp[i] = v; }\n%s' % (N, a))
open(sys.argv[2], 'w').write(s)
print(tp)
