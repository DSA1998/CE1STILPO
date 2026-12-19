#!/bin/bash
# check.sh cand.cpp : prints "size OK|DIFF" ; size = compressed payload estimate (same grid as csz)
f=$1; d=/tmp/claude-0/s/046845785300/golf
sz=$(/tmp/claude-0/s/046845785300/t4/csz.sh $f)
g++ -std=c++23 -O2 -march=native -w -DDEV -DPERFT -o $d/chk_bin $f 2>$d/chk_err || { echo "$sz COMPILE-FAIL"; exit; }
python3 /home/user/ce1stilpo/src/stilpo-4k/minify.py $f > $d/chk_min.cpp && g++ -std=c++23 -O1 -march=native -w -fsyntax-only -xc++ $d/chk_min.cpp 2>>$d/chk_err || { echo "$sz MIN-COMPILE-FAIL"; exit; }
out=$( (sed 's/go nodes 150000/go nodes 60000/' $d/../dg/bench.uci | grep -v quit; printf 'position fen r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1\nperft 3\nposition fen rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8\nperft 3\nposition startpos moves e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4 g8f6 b1c3 a7a6 c1e3 e7e5 d4b3 c8e6 f2f3 f8e7 d1d2 e8g8 e1c1\ngo nodes 50000\nquit\n') | $d/chk_bin | md5sum | cut -c1-8)
echo "$sz $out"
