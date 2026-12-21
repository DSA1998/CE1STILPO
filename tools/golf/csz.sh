#!/bin/sh
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# compressed payload size of a source (subset of build.sh's xz grid); release size is about this + 100
R=$(cd "$(dirname "$0")/../.." && pwd); T=$(mktemp)
python3 "$R/src/stilpo-4k/minify.py" "$1" > "$T"
best=99999; for mf in bt4 bt3; do for nice in 32 40 48 53 64 80 96 128 160 200 273; do for lc in 0 1; do s=$(xz -c --format=lzma --lzma1=preset=9e,lc=$lc,lp=0,pb=0,mf=$mf,nice=$nice < "$T" | wc -c); [ $s -lt $best ] && best=$s; done; done; done; echo $best; rm "$T"
