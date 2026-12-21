# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# add the DEV hooks (go nodes, info nodes/pv) to a variant source: adddev.py in.cpp out.cpp
import sys
s = open(sys.argv[1]).read()
if '#ifdef DEV' not in s:
    for a, b in [('    if (!(++nodes & 1023) && nowMs() - startT > hardT) stopped = 1;\n', '    if (!(++nodes & 1023) && nowMs() - startT > hardT) stopped = 1;\n    if (maxNodes && nodes > maxNodes) stopped = 1;\n'),
                 ('                if (tok == "movetime") mt = v;\n', '                if (tok == "movetime") mt = v;\n                if (tok == "nodes") maxNodes = v, mt = 1e9;\n'),
                 ('int VAL[7] = {100, 320, 330, 500, 900, 0, 0};\n', 'int VAL[7] = {100, 320, 330, 500, 900, 0, 0};\nlong long maxNodes;\n'),
                 ('        cout << "info depth " << d << " score cp " << score << endl;\n', '        cout << "info depth " << d << " score cp " << score << endl;\n        cout << "info nodes " << nodes << " pv " << mvStr(best, s.fl) << endl;\n')]:
        assert s.count(a) == 1, a; s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
