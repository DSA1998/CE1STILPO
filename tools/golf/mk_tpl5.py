# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# mk_tpl.py src.cpp tpl.cpp : mark the search constants of the current source with @name@ placeholders
import sys
s = open(sys.argv[1]).read()
R = [('depth < 6 && ev - 45 * depth', 'depth < @rfpd@ && ev - @rfp@ * depth'),
     ('ev + 233 * depth < alpha', 'ev + @razor@ * depth < alpha'),
     ('depth - 6 - depth / 5 - min((ev - beta) / 220, 3)', 'depth - @nmpb@ - depth / 5 - min((ev - beta) / @nmpd@, 3)'),
     ('ev + 103 * depth + VAL[cap] < alpha', 'ev + @fut@ * depth + VAL[cap] < alpha'),
     ('ev + VAL[cap] + 166 < alpha', 'ev + VAL[cap] + @qsd@ < alpha'),
     ('legal > 6 + depth * depth', 'legal > @lmp@ + depth * depth'),
     ('int(736 + log(depth) * log(legal) * 485)', 'int(@lmrb@ + log(depth) * log(legal) * @lmrm@)'),
     ('hist[mv & 4095] / 8 -', 'hist[mv & 4095] / @lmrh@ -'),
     ('ct[pm[ply + 1]] / 16 -', 'ct[pm[ply + 1]] / @lmrc@ -'),
     ('inCheck(c)) * 834)', 'inCheck(c)) * @lmrk@)'),
     ('clamp(best - se, -77, 77)', 'clamp(best - se, -@chc@, @chc@)'),
     ('min(depth * depth + 2, 62) / 582;', 'min(depth * depth + 2, 62) / @chd@;'),
     ('int delta = 21,', 'int delta = @asp@,'),
     ('hardT = t / 4 + inc, mt = t / 36 + inc / 2', 'hardT = t / @thard@ + inc, mt = t / @tsoft@ + inc / 2')]
for a, b in R:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
