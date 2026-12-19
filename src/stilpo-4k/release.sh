#!/bin/sh
# Make every file of one Stilpo 4K release from the current stilpo.cpp, so all of them always match:
#   stilpo-4k-V-windows-x86_64{-bmi2,-avx2,-modern,}.exe   Windows builds (not size-limited, Threads option)
#   stilpo-4k-V-linux-4096b                                  TCEC 4K entry (launcher + LZMA payload, must be <= 4096 B)
#   stilpo-4k-V-src-readable.cpp / -src-minified.cpp / -src.lzma   the source in its three forms
#   stilpo-4k-V-SHA256SUMS, stilpo-4k-V-release.zip         checksums of all files, everything in one zip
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
# Windows has a 32-bit long: widen it for the timer and node counters
sed -E 's/\blong\b/int64_t/g; s/\b([0-9]+)L\b/int64_t(\1)/g' stilpo.cpp > "$O/win-src.cpp"
CXX=${CXX:-x86_64-w64-mingw32-g++-posix}
build() {
    $CXX -std=c++23 -O3 -flto -DSMP -static -s -w $2 "$O/win-src.cpp" -o "$P-windows-$1.exe"
}
build x86_64-bmi2 "-march=x86-64-v3"                                # AVX2 + hardware PEXT: Intel Haswell+, AMD Zen3+
build x86_64-avx2 "-march=x86-64-v3 -mno-bmi2 -include softpext.h"  # AVX2, software PEXT: AMD Zen1/Zen2
build x86_64-modern "-march=x86-64-v2 -include softpext.h"          # older CPUs with POPCNT
build x86_64 "-march=x86-64 -include softpext.h"                    # any 64-bit CPU
rm "$O/win-src.cpp"
cd "$O"
sha256sum "stilpo-4k-$V"-* > "stilpo-4k-$V-SHA256SUMS"
zip -q -9 "stilpo-4k-$V-release.zip" "stilpo-4k-$V"-*
ls -l
echo "release stilpo-4k-$V: 4K entry $n bytes"
