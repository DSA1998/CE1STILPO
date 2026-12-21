# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
import chess, chess.engine, random, sys
from multiprocessing import Pool
BOOK=open('book.epd').read().split('\n')[:-1]
def work(seed):
    random.seed(seed); sf=chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish'); sf.configure({'Threads':1,'Hash':16})
    out=[]
    for g in range(int(sys.argv[2])):
        b=chess.Board(random.choice(BOOK)); fens=[]
        while not b.is_game_over(claim_draw=True) and b.ply()<300:
            if random.random()<0.04: mv=random.choice(list(b.legal_moves))
            else: mv=sf.play(b,chess.engine.Limit(nodes=1500)).move
            if not b.is_check() and not b.is_capture(mv) and not mv.promotion: fens.append(b.fen())
            b.push(mv)
        out+=random.sample(fens,min(len(fens),40))
    res=[]
    for f in out:
        b=chess.Board(f)
        sc=sf.analyse(b,chess.engine.Limit(depth=10))['score'].pov(b.turn).score(mate_score=3000)
        res.append(f"{f};{sc}")
    sf.quit(); return res
with Pool(3) as p:
    with open(sys.argv[1],'w') as fo:
        for r in p.imap_unordered(work, range(5000, 5000+int(sys.argv[3]))): fo.write('\n'.join(r)+'\n'); fo.flush()
