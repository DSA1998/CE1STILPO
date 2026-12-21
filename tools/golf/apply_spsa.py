# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# apply_spsa.py src.cpp spsa.json out.cpp : write SPSA-tuned search constants into the readable source
import sys, json
s = open(sys.argv[1]).read()
names = ["rfp","razor","nmpb","nmpd","fut","qsd","lmp","lmrb","lmrm","lmrh","lmrc","lmrk","asp","chc","chd","tsoft","thard","rfpd"]
v = dict(zip(names, (round(x) for x in json.load(open(sys.argv[2]))['theta'])))
R = [('if (depth < 8 && ev - 70 * depth >= beta) return ev;', f'if (depth < {v["rfpd"]} && ev - {v["rfp"]} * depth >= beta) return ev;'),
     ('ev + 238 * depth < alpha', f'ev + {v["razor"]} * depth < alpha'),
     ('depth - 4 - depth / 5 - min((ev - beta) / 196, 3)', f'depth - {v["nmpb"]} - depth / 5 - min((ev - beta) / {v["nmpd"]}, 3)'),
     ('ev + 105 * depth + VAL[cap] < alpha', f'ev + {v["fut"]} * depth + VAL[cap] < alpha'),
     ('ev + VAL[cap] + 150 < alpha', f'ev + VAL[cap] + {v["qsd"]} < alpha'),
     ('legal > 3 + depth * depth', f'legal > {v["lmp"]} + depth * depth'),
     ('int(768 + log(depth) * log(legal) * 455)', f'int({v["lmrb"]} + log(depth) * log(legal) * {v["lmrm"]})'),
     ('hist[mv & 4095] / 8 -', f'hist[mv & 4095] / {v["lmrh"]} -'),
     ('ct[pm[ply + 1]] / 16 -', f'ct[pm[ply + 1]] / {v["lmrc"]} -'),
     ('inCheck(c)) * 768)', f'inCheck(c)) * {v["lmrk"]})'),
     ('clamp(best - se, -81, 81)', f'clamp(best - se, -{v["chc"]}, {v["chc"]})'),
     ('min(depth * depth + 2, 62) / 596;', f'min(depth * depth + 2, 62) / {v["chd"]};'),
     ('int delta = 30,', f'int delta = {v["asp"]},'),
     ('hardT = t / 4 + inc, mt = t / 30 + inc / 2', f'hardT = t / {v["thard"]} + inc, mt = t / {v["tsoft"]} + inc / 2')]
for a, b in R:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(sys.argv[3], 'w').write(s)
print(v)
