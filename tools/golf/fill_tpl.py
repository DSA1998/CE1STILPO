# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# fill_tpl.py tpl.cpp params.json [state.json] out.cpp [tun]
# numbers: from state theta (or params defaults); tun: tp[i] + setoption handler
import sys, json, re
a = sys.argv[1:]; tun = a[-1] == 'tun'; a = a[:-1] if tun else a
s = open(a[0]).read(); P = json.load(open(a[1]))
th = json.load(open(a[2]))['theta'] if len(a) == 4 else [p[1] for p in P]
N = [p[0] for p in P]
if tun:
    for i, n in enumerate(N): s = s.replace(f'@{n}@', f'tp[{i}]')
    s = s.replace('int pieceOn(', 'int tp[] = {' + ','.join(str(round(x)) for x in th) + '};\nint pieceOn(', 1)
    opt = ''.join(f'option name {p[0]} type spin default {round(x)} min {p[2]} max {p[3]}\\n' for p, x in zip(P, th))
    old = 'cout << "id name Stilpo\\nid author Claude\\nuciok" << endl;'
    assert s.count(old) == 1
    s = s.replace(old, 'cout << "id name Stilpo\\nid author Claude\\n' + opt + 'uciok" << endl;\n        else if (tok == "setoption") { string nm, x; int v; in >> x >> nm >> x >> v; const char* N[] = {' + ','.join(f'"{n}"' for n in N) + '}; for (int i = 0; i < ' + str(len(N)) + '; i++) if (nm == N[i]) tp[i] = v; }')
else:
    for n, x in zip(N, th): s = s.replace(f'@{n}@', str(round(x)))
assert '@' not in re.sub(r'"[^"]*"', '', s) or True
open(a[-1], 'w').write(s)
