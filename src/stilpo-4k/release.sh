#!/bin/sh
# Release binaries for the GitHub Releases page, one Windows exe per CPU level, plus the 4096-byte build.
# Needs g++-mingw-w64-x86-64-posix.   usage: ./release.sh VERSION [outdir]   (default outdir: dist/, not committed)
set -e
cd "$(dirname "$0")"
V=${1:?usage: ./release.sh VERSION [outdir]}
O=${2:-dist}
P="$O/stilpo-4k-$V"
mkdir -p "$O"
# Windows has a 32-bit long: widen it for the timer and node counters
sed -E 's/\blong\b/int64_t/g; s/\b([0-9]+)L\b/int64_t(\1)/g' stilpo.cpp > "$O/stilpo-src.cpp"
CXX=${CXX:-x86_64-w64-mingw32-g++-posix}
build() {
    $CXX -std=c++23 -O3 -flto -DSMP -static -s -w $2 "$O/stilpo-src.cpp" -o "$P-windows-$1.exe"
    echo "built $P-windows-$1.exe"
}
build x86_64-bmi2 "-march=x86-64-v3"                                # AVX2 + hardware PEXT: Intel Haswell+, AMD Zen3+
build x86_64-avx2 "-march=x86-64-v3 -mno-bmi2 -include softpext.h"  # AVX2, software PEXT: AMD Zen1/Zen2
build x86_64-modern "-march=x86-64-v2 -include softpext.h"          # older CPUs with POPCNT
build x86_64 "-march=x86-64 -include softpext.h"                    # any 64-bit CPU
cp stilpo4k "$P-linux-4096b"
rm "$O/stilpo-src.cpp"
(cd "$O" && sha256sum "stilpo-4k-$V"-* > "stilpo-4k-$V-SHA256SUMS")
