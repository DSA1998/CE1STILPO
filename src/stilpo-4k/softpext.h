// Software PEXT for release builds on CPUs without BMI2 (or with slow microcoded PEXT, AMD Zen1/Zen2).
// Force-included before stilpo.cpp; the later #include <x86intrin.h> in the source is then a no-op.
#include <x86intrin.h>
static inline unsigned long long soft_pext(unsigned long long x, unsigned long long m) {
    unsigned long long r = 0;
    for (unsigned long long bit = 1; m; bit += bit, m &= m - 1)
        if (x & m & -m) r |= bit;
    return r;
}
#define _pext_u64 soft_pext
