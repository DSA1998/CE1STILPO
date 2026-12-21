#!/bin/bash
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# Build the 4096-byte release: stilpo4k (sh launcher + lzma-compressed minified source)
set -e
cd "$(dirname "$0")"
python3 minify.py stilpo.cpp > stilpo.min.cpp
best=99999
for lc in 0 1 2 3; do for mf in hc3 hc4 bt2 bt3 bt4; do for nice in $(seq 8 4 273); do
  s=$(xz --format=lzma --lzma1=preset=9e,lc=$lc,lp=0,pb=0,mf=$mf,nice=$nice < stilpo.min.cpp | wc -c)
  if [ $s -lt $best ]; then best=$s; bp="preset=9e,lc=$lc,lp=0,pb=0,mf=$mf,nice=$nice"; fi
done; done; done
xz --format=lzma --lzma1=$bp < stilpo.min.cpp > payload.lzma
# drop trailing stream bytes (end marker / range-coder flush) as long as lzma -d still emits the whole
# source except trailing whitespace; lzma -d then complains on stderr but the pipe to g++ is complete
keep=$(wc -c < payload.lzma)
for cut in $(seq 1 24); do
  n=$(( $(wc -c < payload.lzma) - cut ))
  if head -c $n payload.lzma | lzma -dc 2>/dev/null | python3 -c "import sys;d=sys.stdin.buffer.read();s=open('stilpo.min.cpp','rb').read();sys.exit(not(s.startswith(d) and d.rstrip()==s.rstrip()))"; then keep=$n; fi
done
head -c $keep payload.lzma > payload.cut && mv payload.cut payload.lzma
OUT=stilpo4k
cat launcher.sh payload.lzma > $OUT
chmod +x $OUT
rm payload.lzma
echo "minified $(wc -c < stilpo.min.cpp)  release $(wc -c < $OUT) bytes"
# smoke test: the 4K launcher itself must compile and answer with a move
printf 'uci\nposition startpos moves e2e4\ngo wtime 1000 btime 1000\n' | (cat; sleep 8) | timeout 60 ./$OUT 2>/dev/null | grep -q "^bestmove [a-h][1-8][a-h][1-8]" && echo "smoke OK" || { echo "SMOKE TEST FAILED: $OUT does not compile or play"; exit 1; }
