# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
import sys, subprocess
from multiprocessing import Pool
D=int(sys.argv[3])
def work(chunk):
    sf=subprocess.Popen(['/usr/games/stockfish'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    sf.stdin.write('setoption name Hash value 16\nisready\n')
    while sf.stdout.readline().strip()!='readyok': pass
    res=[]
    for l in chunk:
        f,sc,r=l.split(';')
        sf.stdin.write(f'ucinewgame\nposition fen {f}\ngo depth {D}\n'); last=None
        while True:
            x=sf.stdout.readline()
            if x.startswith('bestmove'): break
            if ' score ' in x: last=x
        t=last.split(); i=t.index('score')
        v=int(t[i+2]) if t[i+1]=='cp' else (3000 if int(t[i+2])>0 else -3000)
        res.append(f'{f};{v};{r.strip()}')
    sf.stdin.write('quit\n'); return res
if __name__=='__main__':
    import random
    ex=set(l.split(';')[0] for f in ('sf_rl3.txt','sf_rl4.txt') for l in open(f)); L=[l for l in open(sys.argv[1]) if ';' in l and l.split(';')[0] not in ex]; random.seed(8); random.shuffle(L); L=L[:int(sys.argv[4])]
    ch=[L[i:i+500] for i in range(0,len(L),500)]
    with Pool(int(sys.argv[5])) as p, open(sys.argv[2],'w') as fo:
        for n,r in enumerate(p.imap_unordered(work,ch)):
            fo.write('\n'.join(r)+'\n'); fo.flush()
