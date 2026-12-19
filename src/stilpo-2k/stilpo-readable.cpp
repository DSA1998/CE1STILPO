#include <bits/stdc++.h>
using namespace std;
using I = long;
I b[128], G, V[7] = {0, 99, 300, 320, 500, 900}, M = 1e5, L, A, bm, N, lm, x, y, c, g, Y[999], H[16384],
             O[99];
struct E {
  I k, l, d, m;
} T[1 << 20];
I Q(I k, I a, I z, I d) {
  I h = k, n = 0, x, y, u, p, j, r, c, i, m[256], B = -M, s, v, q, f, K, w, C, W, e = 0, P = 0, Z = 0,
    o = N > 4600;
  N = 0;
  for (x = 0; x < 128; x = x + 9 & ~8)
    if (h = h * 31 + (c = b[x]), c)
      y = x / 16 ^ c / 8 % 2 * 7, f = abs(x % 8 * 2 - 7), q = f + abs(y * 2 - 7), N += j = V[r = c & 7],
      j += r < 2       ? y * (o ? 4 - f : y * 5)
           : r > 5 & o ? f % 7 * 5 - y * 20
                       : -q * 3,
      e += c & k ? j : -j;
  E &t = T[h & 1048575];
  for (Y[i = g + L] = h; L && i > 1;)
    if (Y[i -= 2] == h)
      return 0;
  if ((s = t.k - h ? 0 : t.m) && t.d >= d & t.l >= z)
    return t.l;
  for (x = 0; x < 128; x = x + 9 & ~8)
    if ((u = b[x]) & k)
      for (p = u & 7, j = " (:05,,"[p] - 40; r = "VUWFGVE6UW75FGVE6FTXeg84'%F"[j++] - 70;)
        for (r = p < 2 & k < 9 ? -r : r, y = x; !((y += r) & 136 || (c = b[y]) & k);) {
          ;
          if (p < 2 && (r & 7 ? !(c | A) : c))
            break;
          if (c % 8 > 5 || b[G] && abs(y - G) < 2)
            return M;
          Z++;
          if (d > 0 | c)
            K = x << 7 | y, m[n++] = -((K == (A ?: s) ? M << 31
                                        : c           ? M << 29 | c % 8 * 9 - p
                                                      : H[K])
                                           << 14 |
                                       K);
          if (c |
              (p < 2 ? r & 7 | u & 32 | y - x - r
                     : p % 4 == 2 && (r * r > 1 || u & 32 ||
                                      b[f = x + 3 ^ r >> 1 & 7] - k - 4 | b[f ^ 1] | b[f ^ 2] | y - x - r)))
            break;
        }
  O[L + 1] = Z;
  e += Z - O[L] << 2;
  if (d > 0 && (L++, v = -Q(24 - k, -z, 1 - z, d - 3), L--, d += P = v == -M, v >= z))
    return v;
  if (d < 1 && (a = max(a, B = e)) >= z)
    return e;
  if ((W = !P & d > 0) & d < 8 & e - 60 * d >= z)
    return e;
  sort(m, m + n);
  for (i = 0; i < n; i++) {
    x = (j = -m[i] & 16383) >> 7;
    y = j & 127;
    p = (u = b[x]) & 7;
    q = y - x;
    w = q & 7 && p<2> b[y] ? y ^ 16 : y;
    c = b[w];
    if (W & B > -M & !c & i > d * d * 3)
      continue;
    p > 5 &q *q == 4 ? f = x + y >> 1, K = x + 3 ^ q >> 2 & 7 : f = K = 8;
    b[w] = b[x] = 0;
    b[y] = p < 2 & y % 112 < 8 ? k | 37 : u | 32;
    b[f] = b[K];
    b[K] = 0;
    if (A == j & ++L < 2)
      return A = L = 0;
    for (C = d > 2 & i > 2 & !c; G = f, v = -Q(24 - k, C ? ~a : -z, -a, d - 1 - C), v > a & C; C = 0)
      ;
    L--;
    b[K] = b[f];
    b[f] = b[y] = 0;
    b[w] = c;
    b[x] = u;
    if (d > 2 && clock() > lm)
      return 0;
    if (v > B)
      B = v, s = j, L || (bm = j);
    if (v > a && (a = v) >= z) {
      H[j] += !c * d * d;
      break;
    }
  }
  B + M || (B = P ? L - M : 0);
  if (d > 0)
    t = {h, B < z ? -M : B, d, s};
  return B;
}
int main() {
  for (string w; cin >> w && (c = w[0]) - 113; fflush(stdout), G = 8) {
    ;
    if (c == 117)
      puts("id name Stilpo\nuciok");
    if (c == 105)
      puts("readyok");
    if (c == 112) {
      for (x = 0; x < 128; x = x + 9 & ~8)
        if (1)
          b[x] = x - 32ul < 64 ? 0 : (x / 16 % 7 ? 1 : "\4\2\3\5\6\3\2\4"[x & 7]) | 16 >> x / 64;
      g = 0;
    };
    if (w[1] < 58) {
      A = c - 16 * w[1] + 799 << 7 | w[2] - 16 * w[3] + 799;
      Q(8 << g % 2, -M, M, 1);
      g++;
    };
    if (w == "go") {
      for (lm = clock(); cin.get() - 10;)
        cin >> w >> c, w[0] == "wb"[g % 2] && (lm += c * (w[1] < 106 ? 500 : 40));
      for (c = 0; clock() < lm;)
        Q(8 << g % 2, -M, M, ++c);
      x = bm >> 7;
      y = bm & 127;
      printf("bestmove %c%c%c%c%s\n", x % 8 + 97, 56 - x / 16, y % 8 + 97, 56 - y / 16,
             "q" + (b[x] % 8 > 1 | y % 112 > 7));
    }
  }
}
