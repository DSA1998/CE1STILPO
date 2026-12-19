#!/bin/sh
# Windows release binaries, one per CPU level (Stockfish-style). Needs g++-mingw-w64-x86-64-posix.
# usage: ./release.sh [outdir]   (default: dist/, not committed; copy a finished set to ../../engine/stilpo-<version>/)
set -e
cd "$(dirname "$0")"
O=${1:-dist}
mkdir -p "$O"
# Windows has a 32-bit long: widen it for the timer and node counters
sed -E 's/\blong\b/int64_t/g; s/\b([0-9]+)L\b/int64_t(\1)/g' stilpo.cpp > "$O/stilpo-src.cpp"
CXX=${CXX:-x86_64-w64-mingw32-g++-posix}
build() {
    $CXX -std=c++23 -O3 -flto -DSMP -static -s -w $2 "$O/stilpo-src.cpp" -o "$O/stilpo-4k-windows-$1.exe"
    echo "built stilpo-4k-windows-$1.exe"
}
build x86-64-bmi2 "-march=x86-64-v3"                                # AVX2 + hardware PEXT: Intel Haswell+, AMD Zen3+
build x86-64-avx2 "-march=x86-64-v3 -mno-bmi2 -include softpext.h"  # AVX2, software PEXT: AMD Zen1/Zen2
build x86-64-sse41-popcnt "-march=x86-64-v2 -include softpext.h"    # older CPUs with POPCNT
build x86-64 "-march=x86-64 -include softpext.h"             # any 64-bit CPU
rm "$O/stilpo-src.cpp"
