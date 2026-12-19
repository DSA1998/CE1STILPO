#!/bin/sh
# compressed payload size of a source (same xz params grid subset)
python3 /home/user/ce1stilpo/src/stilpo-4k/minify.py $1 > /tmp/claude-0/s/046845785300/scratchpad/csz_$$.cpp
best=99999; for mf in bt4 bt3; do for nice in 32 40 48 53 64 80 96 128 160 200 273; do for lc in 0 1; do s=$(xz -c --format=lzma --lzma1=preset=9e,lc=$lc,lp=0,pb=0,mf=$mf,nice=$nice < /tmp/claude-0/s/046845785300/scratchpad/csz_$$.cpp | wc -c); [ $s -lt $best ] && best=$s; done; done; done; echo $best; rm /tmp/claude-0/s/046845785300/scratchpad/csz_$$.cpp
