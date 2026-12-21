#!/bin/sh
# Make every file of one Stilpo 4K release from the current stilpo.cpp, so all of them always match:
#   stilpo-4k-V-windows-x86_64{-avx2,-modern,}.exe         Windows builds (not size-limited)
#   stilpo-4k-V-linux-4096b                                  TCEC 4K entry (launcher + LZMA payload, must be <= 4096 B)
#   stilpo-4k-V-source.zip                                   the source in three forms: -src-readable.cpp, -src-minified.cpp, -src.lzma
#   LICENSE.txt                                              GPL-3.0 text (must ship with every binary)
#   stilpo-4k-V-SHA256SUMS, stilpo-4k-V-release.zip         checksums of all files, everything in one zip
# Output folder: dist/stilpo-4k-V/ with exactly these files: the windows exes, linux-4096b, source.zip, LICENSE.txt, SHA256SUMS, release.zip.
# Needs g++-mingw-w64-x86-64-posix, xz, zip.   usage: ./release.sh VERSION [outdir]   (default outdir: dist/, not committed)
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
# Windows builds use the full UCI front end (-DOB: FEN, Threads); the 4K entry uses the TCEC one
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
zip -q -9 "stilpo-4k-$V-source.zip" "stilpo-4k-$V-src-readable.cpp" "stilpo-4k-$V-src-minified.cpp" "stilpo-4k-$V-src.lzma"
rm "stilpo-4k-$V-src-readable.cpp" "stilpo-4k-$V-src-minified.cpp" "stilpo-4k-$V-src.lzma"
sha256sum "stilpo-4k-$V"-* LICENSE.txt > "stilpo-4k-$V-SHA256SUMS"
zip -q -9 "stilpo-4k-$V-release.zip" "stilpo-4k-$V"-* LICENSE.txt
ls -l
echo "release stilpo-4k-$V: 4K entry $n bytes"
