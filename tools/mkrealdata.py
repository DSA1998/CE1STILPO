#!/usr/bin/env python3
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
"""Real-game tuning positions (rules: ROADMAP e1): early positions of TCEC/CCC/CCRL games with a deep Lichess eval.
usage: mkrealdata.py positions_labeled.csv out.txt [min_depth]
out lines: fen;score(side to move, cp);result(white POV, mean game score)   -- the format tools/tune6.py reads.
Quiet filter (same rule as gendata2.py): not in check and the best move is no capture / promotion; |cp| < 2000."""
import sys, csv, chess
src, out = sys.argv[1], sys.argv[2]; dmin = int(sys.argv[3]) if len(sys.argv) > 3 else 30
n = kept = 0
with open(src, newline='') as f, open(out, 'w', newline='\n') as fo:
    for r in csv.DictReader(f):
        n += 1
        if not r['game_n'] or not r['li_cp_w'] or not r['li_depth'] or not r['li_best']: continue
        if int(r['li_depth']) < dmin or int(r['game_n']) < 1: continue
        cp = int(r['li_cp_w'])
        if abs(cp) >= 2000: continue
        b = chess.Board(r['epd'] + ' 0 1')
        try: mv = chess.Move.from_uci(r['li_best'])
        except ValueError: continue
        if b.is_check() or mv not in b.legal_moves or b.is_capture(mv) or mv.promotion: continue
        g = int(r['game_n']); res = (int(r['white_wins']) + 0.5 * int(r['draws'])) / g
        fo.write(f"{b.fen()};{cp if b.turn else -cp};{res:.3f}\n"); kept += 1
print(f"rows {n}  kept {kept}")
