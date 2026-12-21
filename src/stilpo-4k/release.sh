#!/bin/sh
# Copyright (c) 2026 DSA1998. SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
# Make one Stilpo 4K release from the current stilpo.cpp, so every file matches. Release assets (GitHub Releases):
#   stilpo-4k-V-windows-x86_64.exe          Windows, any 64-bit CPU         } same engine as the 4K entry (search,
#   stilpo-4k-V-windows-x86_64-modern.exe   Windows, POPCNT (x86-64-v2)     }  evaluation, time use identical), built
#   stilpo-4k-V-windows-x86_64-avx2.exe     Windows, AVX2 (x86-64-v3)       }  with -DOB: GUI UCI extras only
#   stilpo-4k-V-linux-4096b                 TCEC 4K entry: launcher + LZMA payload, <= 4096 B, TCEC 4k UCI subset only
#   stilpo-4k-V-source.zip                  source: readable .cpp, minified .cpp, .lzma payload, LICENSE.txt
#   LICENSE.txt                             GPL-3.0 (applies to all code and every file above)
# Also stilpo-4k-V-release.zip: the same files in one zip, to hand over (not itself an asset).
# Tag and upload are done by the user. Needs g++-mingw-w64-x86-64-posix, xz, zip.
# usage: ./release.sh VERSION [outdir]   (default outdir: dist/, not committed)
set -e
cd "$(dirname "$0")"
V=${1:?usage: ./release.sh VERSION [outdir]}
O=${2:-dist}/stilpo-4k-$V
P="$O/stilpo-4k-$V"
rm -rf "$O"; mkdir -p "$O"
./build.sh                                   # refresh stilpo.min.cpp and stilpo4k from stilpo.cpp
n=$(wc -c < stilpo4k)
[ "$n" -le 4096 ] || { echo "stilpo4k is $n bytes, over 4096"; exit 1; }
cp stilpo.cpp "$P-src-readable.cpp"
cp stilpo.min.cpp "$P-src-minified.cpp"
sed 1,4d stilpo4k > "$P-src.lzma"
cp stilpo4k "$P-linux-4096b"
cp ../../LICENSE "$O/LICENSE.txt"
# Windows builds add the GUI front end (-DOB: position fen, Threads, movetime, go infinite/stop); the 4K entry has the TCEC one
# Windows has a 32-bit long: widen it for the timer and node counters
sed -E 's/\blong\b/int64_t/g; s/\b([0-9]+)L\b/int64_t(\1)/g' stilpo.cpp > "$O/win-src.cpp"
CXX=${CXX:-x86_64-w64-mingw32-g++-posix}
build() {
    $CXX -std=c++23 -O3 -flto -static -s -w -DOB $2 "$O/win-src.cpp" -o "$P-windows-$1.exe"
}
build x86_64-avx2 "-march=x86-64-v3"     # AVX2: Intel Haswell+, AMD Zen 1+
build x86_64-modern "-march=x86-64-v2"   # older CPUs with POPCNT
build x86_64 "-march=x86-64"             # any 64-bit CPU
rm "$O/win-src.cpp"
cd "$O"
zip -q -9 "stilpo-4k-$V-source.zip" "stilpo-4k-$V-src-readable.cpp" "stilpo-4k-$V-src-minified.cpp" "stilpo-4k-$V-src.lzma" LICENSE.txt
rm "stilpo-4k-$V-src-readable.cpp" "stilpo-4k-$V-src-minified.cpp" "stilpo-4k-$V-src.lzma"
zip -q -9 "stilpo-4k-$V-release.zip" "stilpo-4k-$V"-* LICENSE.txt
ls -l
echo "release stilpo-4k-$V: 4K entry $n bytes"
