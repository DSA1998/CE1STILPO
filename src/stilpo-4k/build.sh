#!/bin/bash
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# Build the two 4096-byte entries (sh launcher + lzma-compressed minified source), same engine, fixed settings:
#   stilpo4k-mini  Stilpo-mini: 1 thread, 8 MiB hash          (from stilpo-mini.min.cpp)
#   stilpo4k-tcec  Stilpo-tcec: 256 threads, 256 GiB hash      (from stilpo-tcec.min.cpp, minified with TCEC defined)
# Both take only the TCEC 4k rules' UCI subset. Each must be <= 4096 B and pass the smoke test.
set -e
cd "$(dirname "$0")"
pack() {  # pack NAME [MACRO]
  MIN=stilpo-$1.min.cpp OUT=stilpo4k-$1 PAY=payload-$1.lzma
  python3 minify.py stilpo.cpp $2 > $MIN
  # smallest result over the whole lc x match finder x nice grid (threads: liblzma releases the GIL)
  bp=$(python3 - $MIN <<'EOF'
import lzma, sys
from concurrent.futures import ThreadPoolExecutor
d = open(sys.argv[1], 'rb').read()
MF = dict(hc3=lzma.MF_HC3, hc4=lzma.MF_HC4, bt2=lzma.MF_BT2, bt3=lzma.MF_BT3, bt4=lzma.MF_BT4)
def size(a):
    lc, mf, nice = a
    f = {'id': lzma.FILTER_LZMA1, 'preset': 9 | lzma.PRESET_EXTREME, 'dict_size': 1 << 16, 'lc': lc, 'lp': 0, 'pb': 0, 'mf': MF[mf], 'nice_len': nice}
    return len(lzma.compress(d, format=lzma.FORMAT_ALONE, filters=[f]))
grid = [(lc, mf, n) for lc in range(4) for mf in MF for n in range(8, 274, 4)]
with ThreadPoolExecutor(4) as ex:
    best = min(zip(ex.map(size, grid), range(len(grid))))[1]
sys.stdout.write('preset=9e,lc=%d,lp=0,pb=0,mf=%s,nice=%d' % grid[best])
EOF
)
  xz --format=lzma --lzma1=$bp < $MIN > $PAY
  # drop trailing stream bytes (end marker / range-coder flush) as long as lzma -d still emits the whole
  # source except trailing whitespace; lzma -d then complains on stderr but the pipe to g++ is complete
  size=$(wc -c < $PAY) keep=$size
  for cut in $(seq 1 24); do
    n=$(( size - cut ))
    if head -c $n $PAY | lzma -dc 2>/dev/null | python3 -c "import sys;d=sys.stdin.buffer.read();s=open('$MIN','rb').read();sys.exit(not(s.startswith(d) and d.rstrip()==s.rstrip()))"; then keep=$n; fi
  done
  { cat launcher.sh; head -c $keep $PAY; } > $OUT
  chmod +x $OUT
  rm $PAY
  n=$(wc -c < $OUT)
  echo "$OUT: minified $(wc -c < $MIN)  release $n bytes"
  [ "$n" -le 4096 ] || { echo "$OUT is over 4096 bytes"; return 1; }
}
smoke() {  # the 4K launcher itself must compile and answer with a real move (not the empty move a1a1)
  printf 'uci\nposition startpos moves e2e4\ngo wtime 1000 btime 1000 winc 10 binc 10\nquit\n' | timeout 60 ./stilpo4k-$1 2>/dev/null |
    grep -E "^bestmove [a-h][1-8][a-h][1-8]" | grep -qvE "^bestmove ([a-h][1-8])\1" && echo "stilpo4k-$1 smoke OK" ||
    { echo "SMOKE TEST FAILED: stilpo4k-$1 does not compile or play"; exit 1; }
}
pack mini & a=$!
pack tcec TCEC & b=$!
wait $a
wait $b
smoke mini   # one after the other: tcec runs 256 threads
smoke tcec
