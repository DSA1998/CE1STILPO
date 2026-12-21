# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
import sys, subprocess, json
# greedy.py base.cpp reps.json out.cpp : apply each (a,b) only if it lowers compressed size and keeps output hash
base=open(sys.argv[1]).read(); R=json.load(open(sys.argv[2]))
def chk(s):
    open('gtmp.cpp','w').write(s)
    o=subprocess.run(['./check.sh','gtmp.cpp'],capture_output=True,text=True).stdout.split()
    return int(o[0]), o[1]
sz,h=chk(base); print('base',sz,h)
for a,b in R:
    if base.count(a)!=1: print('skip',a[:40]); continue
    t=base.replace(a,b); s2,h2=chk(t)
    ok = s2<sz and h2==h
    print('ok ' if ok else 'no ', s2, a[:50])
    if ok: base,sz=t,s2
open(sys.argv[3],'w').write(base); print('final',sz)
