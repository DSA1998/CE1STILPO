# Stilpo

C++23, Code Golf.

| Edition | Size Limit | Opponent | Status |
| :--- | :--- | :--- | :--- |
| **Stilpo 2K** | 2,048 bytes | Micro-Max 4.8 | Avg. +58.5 Elo (95% CI: -39.2 to +166.5) |
| **Stilpo 4K** | TCEC 4K rules: LZMA (`xz .lzma`, LZMA1) → 4,096 bytes | ice4, 4ku | Improving (4,067 bytes) |


## Version

Pre-built binaries of **Stilpo 4K** are available on the [Releases](../../releases) page. The latest development version (4,067 bytes; Lazy SMP, Kogge-Stone sliders, LMR on captures) is maintained in `src/stilpo-4k/`.



## configuration

```
Project Structure

• src/stilpo-2k/: 2 KB variant (stilpo.cpp [2,044 B], stilpo-readable.cpp).
• src/stilpo-4k/: 4 KB variant (stilpo.cpp, stilpo.min.cpp, stilpo4k [4,096 B], build scripts).
• tools/: Utilities for matches, SPSA/Texel tuning, and 4 KB packing (tools/README.md).
• dataset/: Datasets and scripts for tuning and testing (dataset/README.md).
```

## build

```sh
# 2K
g++ -std=c++23 -O2 -o stilpo src/stilpo-2k/stilpo.cpp

# 4K (with Lazy SMP and Threads option)
g++ -std=c++23 -O3 -march=native -pthread -o stilpo src/stilpo-4k/stilpo.cpp

# 4,096-byte packed build -> src/stilpo-4k/stilpo4k
src/stilpo-4k/build.sh

# Release bundle (exe, 4K build, checksums, zip -> src/stilpo-4k/dist/stilpo-4k-<ver>/; requires g++-mingw-w64-x86-64-posix)
src/stilpo-4k/release.sh 1.0
```

stilpo-2k/stilpo.cpp contains unprintable bytes in its strings so compile the file as-is.


(supported by OPUS5.5)
