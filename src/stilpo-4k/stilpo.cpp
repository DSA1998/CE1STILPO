// Stilpo 4K - readable source. The 4096-byte release is produced by build.sh
// (minify -> lzma -> self-extracting launcher), following the TCEC 4K rules.
// Copyright (c) 2026 DSA1998. Licensed under the GNU General Public License v3.0 or later (see LICENSE).
#include <bits/stdc++.h>
using namespace std;
#ifdef DEV
#define OB
#endif
using U = uint64_t;

// ---------------------------------------------------------------- bitboards
const U FA = 0x0101010101010101, FH = FA << 7;
U adj(U b) { return b << 1 & ~FA | b >> 1 & ~FH; }
U knight(U b) {
    U a = adj(b), c = adj(a) ^ b;  // single-bit b only
    return a << 16 | a >> 16 | c << 8 | c >> 8;
}


// attacks of a piece (1 knight .. 5 king); sliders by obstruction difference: on each line, one subtraction takes
// everything from the nearest blocker below to the nearest blocker above. LN: the lines through a square, without it
// (0, 1 diagonals, 2 file, 3 rank, 4 unused squares)
U KT[64], LN[64][5];
U attacks(int pt, int sq, U occ) {
    U b = 1ULL << sq, a = 0;
    if (pt < 2) return knight(b);
    if (pt > 4) return KT[sq];
    for (int d = pt % 2 * 2; d < 2 + pt / 3 * 2; d++) {
        U l = LN[sq][d], o = l & occ, u = o & -b;
        a |= l & 2 * (u & -u) - bit_floor(o & b - 1 | 1);
    }
    return a;
}

// ---------------------------------------------------------------- position
// Always stored from the side to move's point of view: the side to move plays "up".
struct Pos {
    U c[2], p[6], ep, cr;  // cr: rooks that may still castle
    int fl, fifty;  // fl: side to move is black
};

void flip(Pos& s) {
    U* w = (U*)&s;  // words: c[2], p[6], ep, cr
    swap(w[0], w[1]);
    for (int i = 0; i < 10; i++) w[i] = byteswap(w[i]);
    s.fl ^= 1;
}

int pieceOn(Pos& s, int sq) {
    int i = 0;
    while (i < 6 && !(s.p[i] >> sq & 1)) i++;
    return i;
}

bool attacked(Pos& s, int sq) {
    U t = s.c[1], a = adj(1ULL << sq) << 8 & s.p[0];
    for (int pt = 1; pt < 4; pt++) a |= attacks(pt, sq, s.c[0] | t) & (s.p[pt] | (pt > 1) * s.p[4]);
    return (a | KT[sq] & s.p[5]) & t;
}

bool inCheck(Pos& s) { return attacked(s, countr_zero(s.p[5] & s.c[0])); }

// move = from | to << 6 | promo << 12
int gen(Pos& s, int* m, bool caps) {
    int n = 0;
    U us = s.c[0], them = s.c[1], occ = us | them, pw = s.p[0] & us;
    auto addPawn = [&](U to, int off) {
        for (; to; to &= to - 1) {
            int t = countr_zero(to), f = t - off;
            if (t > 55)
                for (int pr = 4; pr > caps * 3; pr--) m[n++] = f | t << 6 | pr << 12;
            else
                m[n++] = f | t << 6;
        }
    };
    U one = pw << 8 & ~occ;
    addPawn(one & ~0ULL << caps * 56, 8);
    if (!caps) addPawn((one & 0xFF0000) << 8 & ~occ, 16);
    addPawn(pw << 9 & ~FA & (them | s.ep), 9);
    addPawn(pw << 7 & ~FH & (them | s.ep), 7);
    for (int pt = 1; pt < 6; pt++)
        for (U b = s.p[pt] & us; b; b &= b - 1) {
            int f = countr_zero(b);
            for (U a = attacks(pt, f, occ) & (caps ? them : ~us); a; a &= a - 1) m[n++] = f | countr_zero(a) << 6;
        }
    if (!caps) {
        if (s.cr & 128 && !(occ & 96) && !attacked(s, 4) && !attacked(s, 5)) m[n++] = 388;
        if (s.cr & 1 && !(occ & 14) && !attacked(s, 4) && !attacked(s, 3)) m[n++] = 132;
    }
    return n;
}

bool make(Pos& s, int m) {
    int f = m & 63, t = m >> 6 & 63, pr = m >> 12, pc = pieceOn(s, f), cp = pieceOn(s, t);
    U F = 1ULL << f, T = 1ULL << t;
    s.fifty++;
    if (cp < 6) s.c[1] ^= T, s.p[cp] ^= T, s.fifty = 0;
    s.c[0] ^= F | T;
    s.p[pc] ^= F | T;
    if (!pc) {
        s.fifty = 0;
        if (T == s.ep) s.c[1] ^= T >> 8, s.p[0] ^= T >> 8;
        if (pr) s.p[0] ^= T, s.p[pr] ^= T;
    }
    s.ep = !pc && t - f == 16 ? T >> 8 : 0;
    if (pc == 5 && abs(t - f) == 2) {
        U r = t > f ? 0xA0 : 9;
        s.c[0] ^= r;
        s.p[3] ^= r;
    }
    s.cr &= ~(F | T | (pc == 5) * 255);
    if (inCheck(s)) return 0;
    flip(s);
    return 1;
}

U hashPos(Pos& s) {
    U h = s.fl, *w = (U*)&s;
    for (int i = 0; i < 10; i++) h = (h ^ w[i]) * 0x9E3779B97F4A7C15, h ^= h >> 31;
    return h;
}

// ---------------------------------------------------------------- evaluation
#define S(a, b) ((a) + (b) * 65536)
// eval parameters, packed mg + eg * 65536. Layout:
// 0 material[6] | 6 rank[6][8] | 54 file[6][8] | 102 mobility[4] | 106 passed[8]
// 114 doubled | 115 isolated | 116 protected | 117 bishop pair | 118 rook open | 119 rook semi-open
// 120 king shield | 121 king attack[4] | 125 tempo | 126 piece attacked by pawn | 127 passer own king dist
// 128 passer enemy king dist | 129 phalanx | 130 king on pawnless file | 131 piece attacked by pawn (side not to move)
// 132 blocked passer | 133 threat: minor on rook/queen, rook or queen on queen
// 134 own pawns on bishop colour | 135 safe space (c-f, ranks 2-4, not pawn-attacked) | 136 king-ring attackers^2
int P[137] = {S(84, 98), S(373, 277), S(373, 302), S(501, 510), S(1277, 881), S(1125, 1008), S(-4, -4), S(-5, 9), S(-10, 0), S(-2, 6), S(0, 20), S(41, 18), S(32, 97), S(-4, -4), S(-17, -25), S(1, -1), S(7, 30), S(23, 42), S(26, 45), S(54, 23), S(13, 2), S(-112, -3), S(-5, -44), S(20, -38), S(8, -5), S(12, -4), S(13, 2), S(8, -5), S(-22, -2), S(-43, -6), S(14, -26), S(-10, -21), S(-3, -14), S(-2, 3), S(23, 5), S(46, 5), S(28, 10), S(41, 0), S(32, -140), S(36, -113), S(13, -59), S(-2, -8), S(7, 3), S(10, 7), S(8, 3), S(-12, -14), S(-69, 59), S(-89, 87), S(-117, 95), S(-144, 101), S(-168, 114), S(-161, 122), S(-107, 101), S(-104, 1), S(-18, -12), S(-13, -6), S(5, -20), S(12, -19), S(4, -18), S(22, -16), S(6, -11), S(-8, -19), S(-22, -48), S(2, -20), S(7, -3), S(20, 2), S(20, 1), S(17, -5), S(10, -19), S(-7, -48), S(-8, -32), S(1, -18), S(9, -30), S(3, -15), S(1, -14), S(0, -15), S(5, -22), S(-5, -42), S(-7, -10), S(4, -11), S(9, -13), S(21, -13), S(25, -19), S(26, -17), S(-1, -9), S(-9, -16), S(18, -68), S(13, -38), S(15, -28), S(19, -18), S(19, -17), S(19, -15), S(25, -41), S(24, -64), S(48, -21), S(41, -2), S(20, 0), S(-19, 5), S(10, -5), S(-16, 11), S(37, 3), S(41, -21), S(8, -3), S(8, 1), S(6, 3), S(6, -4), S(-2, -2), S(-28, -15), S(-48, 17), S(-57, 52), S(-47, 90), S(-48, 138), S(24, 97), S(-2, -2), S(-15, -21), S(-9, -5), S(16, 10), S(21, 76), S(45, -7), S(16, 17), S(16, -3), S(5, -3), S(6, -1), S(12, -2), S(4, 19), S(32, 8), S(-67, -11), S(16, -20), S(-8, 23), S(8, 4), S(-22, -3), S(-61, -98), S(-8, -34), S(53, 14), S(6, 8), S(11, -10), S(5, 1)};
#ifdef TRACE
double TR[138];
int trs;
#define ADD(i, k) (sc += P[i] * (k), TR[i] += trs * (int)(k))
#else
#define ADD(i, k) (sc += P[i] * (k))
#endif

int evaluate(Pos& s) {
    int sc = 0, ph = 0;
#ifdef TRACE
    trs = 1;
#endif
    ADD(125, 1);
    Pos t = s;
    for (int side = 0; side < 2; side++) {
        int ks = countr_zero(t.p[5] & t.c[0]), ek = countr_zero(t.p[5] & t.c[1]);
        U us = t.c[0], them = t.c[1], occ = us | them, myp = t.p[0] & us, thp = t.p[0] & them;
        U thAtt = adj(thp) >> 8, kz = KT[ek];
        int ka = 0;
        ADD(135, popcount(0x3C3C3C00 & ~thAtt & ~myp));
        ADD(117, popcount(t.p[2] & us) > 1);
        ADD(129, popcount(myp & adj(myp)));
        ADD(116, popcount(myp & adj(myp) << 8));
        ADD(side ? 131 : 126, popcount(thAtt & us & ~myp));
                for (int pt = 0; pt < 6; pt++)
            for (U b = t.p[pt] & us; b; b &= b - 1) {
                int sq = countr_zero(b), r = sq >> 3, f = sq & 7;
                U file = FA << f, ad = adj(file), ahead = ~0ULL << sq << 8;
                ph += 0x41210 >> pt * 4 & 15;
                ADD(pt, 1);
                ADD(6 + pt * 8 + r, 1);
                ADD(54 + pt * 8 + f, 1);
                if (!pt) {
                    if (!(thp & (file | ad) & ahead)) {
                        ADD(106 + r, 1);
                        ADD(132, them >> sq + 8 & 1);
                        ADD(127, max(abs(ks / 8 - r - 1), abs(ks % 8 - f)));
                        ADD(128, max(abs(ek / 8 - r - 1), abs(ek % 8 - f)));
                    }
                    ADD(114, !!(myp & file & ahead));
                    ADD(115, !(myp & ad));
                } else if (pt < 5) {
                    U a = attacks(pt, sq, occ);
                    ADD(101 + pt, popcount(a & ~us & ~thAtt));
                    ADD(120 + pt, popcount(a & kz));
                    ka += !!(a & kz);
                    if (pt == 2) ADD(134, popcount(myp & (0x55AA55AA55AA55AA ^ -(r + f & 1))));
                    ADD(133, popcount(a & them & (t.p[4] | (pt < 3) * t.p[3])));
                    ADD(thp & file ? 119 : 118, pt == 3 && !(myp & file));
                } else {
                    U m = 0x10100ULL << sq;
                    ADD(120, popcount(myp & (m | adj(m))));
                    ADD(130, !(myp & file));
                }
            }
        ADD(136, ka * ka);
        flip(t);
        sc = -sc;
#ifdef TRACE
        trs = -trs;
#endif
    }
    ph = min(ph, 24);
    int sp = 8 - popcount(s.p[0] & s.c[(sc + 0x8000) >> 16 < 0]);
#ifdef TRACE
    TR[137] = (128 - sp * sp) / 128.;
    cout << ph;
    for (int i = 0; i < 138; i++)
        if (TR[i]) cout << ' ' << i << ':' << TR[i], TR[i] = 0;
    cout << '\n';
#endif
    return ((int16_t)sc * ph + ((sc + 0x8000) >> 16) * (128 - sp * sp) / 128 * (24 - ph)) / 24;
}

// ---------------------------------------------------------------- search
struct TTE {
    U key;
    int16_t score, move;
    uint8_t depth, flag;  // flag: 0 exact, 1 lower bound, 2 upper bound
    int16_t ev;  // raw static eval cache
};
const int MATE = 30000, INF = 32000;
// Build configurations differ only here and in the UCI front end (search and evaluation are the same):
//   OB (Windows exes, test builds): Threads and Hash are UCI options, defaults 1 thread, 64 MiB (as v1.0)
//   TCEC (4K Stilpo-tcec):          256 threads, 2^34 entries x 16 B = 256 GiB
//   default (4K Stilpo-mini):       1 thread, 2^19 entries x 16 B = 8 MiB
// The TT is calloc'ed at startup and halved until the allocation succeeds, so a machine without the memory still plays.
#ifdef OB
int nThreads = 1;
U TTN = 1 << 22;
#else
#ifdef TCEC
int nThreads = 256;
U TTN = 1ULL << 34;
#else
int nThreads = 1;
U TTN = 1 << 19;
#endif
#endif
TTE* tt;
// Lazy SMP: search state is per thread, the TT is shared, helpers run their own iterative deepening
thread_local int CH[32768], hist[4096], CT[384][384], pm[130], killer[128], rootBest;
thread_local U H[1100], nodes;
volatile int stopped;
int gameLen;
long startT, hardT;

long nowMs() { return chrono::steady_clock::now().time_since_epoch() / 1ms; }

int VAL[7] = {100, 320, 330, 500, 900};
#ifdef DEV
long maxNodes;  // dev builds: "go nodes N" for deterministic test-suite / bench measurements
#endif
#ifdef OB
// GUI front end only: a reader thread queues the input, so "stop"/"quit" can end a search ("go infinite")
// and "isready" is answered at once. The search itself is the same code on the same thread as the 4K build.
mutex QM;
condition_variable QC;
deque<string> Q;
bool stopPending() {
    lock_guard g(QM);
#ifdef DEV
    return Q.size() && Q[0] == "stop";  // piped bench input ends with "quit": let the last search finish
#else
    return Q.size() && (Q[0] == "stop" || Q[0] == "quit");
#endif
}
bool readLine(string& l) {
    unique_lock g(QM);
    QC.wait(g, [] { return Q.size(); });
    l = Q.front();
    Q.pop_front();
    return l != "quit";
}
#endif

int search(Pos& s, int alpha, int beta, int depth, int ply, int nul) {
    if (!(++nodes & 1023) && nowMs() - startT > hardT) stopped = 1;
#ifdef OB
    if (!(nodes & 1023) && stopPending()) stopped = 1;
#endif
#ifdef DEV
    if (maxNodes && nodes > maxNodes) stopped = 1;
#endif
    if (stopped) return 0;
    int chk = inCheck(s), pv = beta - alpha > 1;
    if (chk) depth = max(depth + 1, 1);
    int qs = depth <= 0;
    U h = hashPos(s);
    if (ply) {
        if (s.fifty > 99) return 0;
        for (int i = gameLen + ply - 2; i >= 0 && i >= gameLen + ply - s.fifty; i -= 2)
            if (H[i] == h) return 0;
    }
    H[gameLen + ply] = h;
    TTE& e = tt[h & (TTN - 1)];
    int ttm = e.key == h ? e.move : 0;
    int tv = e.score;
    if (e.key == h && ply && !pv && e.depth >= depth)
        if (e.flag == 0 || (e.flag == 1 ? tv >= beta : tv <= alpha)) return tv;
    U mk = 0;
    for (U b : s.p) mk = (mk ^ popcount(b & s.c[0]) << 4 ^ popcount(b & s.c[1])) * 0x9E3779B97F4A7C15;
    int *c1 = CH + (mk >> 50), *c2 = CH + 16384 + ((s.p[0] * 0x9E3779B97F4A7C15 ^ s.p[0] & s.c[0]) * 0x9E3779B97F4A7C15 >> 50),
        raw = e.key == h ? e.ev : evaluate(s), se = chk ? -INF : raw + (*c1 + *c2) / 256, ev = se, best = -INF, alpha0 = alpha;
    if (e.key == h && e.flag != (tv > ev ? 2 : 1)) ev = tv;
    if (ply > 120) return ev;
    if (qs) {
        if (ev >= beta) return ev;
        alpha = max(alpha, ev);
        best = ev;
    } else if (!pv && !chk) {
        if (depth < 6 && ev - 45 * depth >= beta) return ev;
        if (nul && depth > 2 && ev >= beta && (s.c[0] & ~s.p[0] & ~s.p[5])) {
            Pos n = s;
            flip(n);
            n.ep = 0;
            int v = -search(n, -beta, 1 - beta, depth - 6 - depth / 5 - min((ev - beta) / 220, 3), ply + 1, 0);
            if (v >= beta) return v;
        }
    }
    if (!qs && depth > 3 && !ttm) depth--;
    int m[256], sc[256], n = gen(s, m, qs), legal = 0, quiets[256], nq = 0, *ct = CT[pm[ply]];
    for (int i = 0; i < n; i++) {
        int cap = pieceOn(s, m[i] >> 6 & 63);
        sc[i] = m[i] == ttm ? 1 << 30 : cap < 6 ? (1 << 20) + VAL[cap] * 8 - pieceOn(s, m[i] & 63)
              : m[i] == killer[ply] ? 1 << 19 : hist[m[i] & 4095] + ct[pieceOn(s, m[i] & 63) * 64 + (m[i] >> 6 & 63)];
    }
    for (int i = 0; i < n; i++) {
        int j = max_element(sc + i, sc + n) - sc;
        swap(m[i], m[j]);
        swap(sc[i], sc[j]);
        int mv = m[i], cap = pieceOn(s, mv >> 6 & 63), quiet = cap > 5 && !(mv >> 12);
        if (!qs && !pv && !chk && legal && depth < 8 && ev + 103 * depth + VAL[cap] < alpha) break;
        if (qs && !(mv >> 12) && (ev + VAL[cap] + 166 < alpha || VAL[cap] < VAL[pieceOn(s, mv & 63)] && adj(s.p[0] & s.c[1]) >> 8 >> (mv >> 6 & 63) & 1)) continue;
        if (!pv && !chk && quiet && best > -MATE + 500 && legal > 6 + depth * depth) break;
        Pos c = s;
        if (!make(c, mv)) continue;
        legal++;
        pm[ply + 1] = pieceOn(s, mv & 63) * 64 + (mv >> 6 & 63);
        int v;
        if (qs || legal == 1)
            v = -search(c, -beta, -alpha, depth - 1, ply + 1, 1);
        else {
            int r = depth > 2 && quiet ? max(0, int(736 + log(depth) * log(legal) * 485) - pv * 1024 - hist[mv & 4095] / 8 - ct[pm[ply + 1]] / 16 - (mv == killer[ply] || inCheck(c)) * 834) / 1024 : depth > 2 && legal > 3;
            v = -search(c, -alpha - 1, -alpha, depth - 1 - r, ply + 1, 1);
            if (v > alpha && r) v = -search(c, -alpha - 1, -alpha, depth - 1, ply + 1, 1);
            if (v > alpha && v < beta) v = -search(c, -beta, -alpha, depth - 1, ply + 1, 1);
        }
        if (stopped) return 0;
        if (v > best) {
            best = v;
            if (!ply) rootBest = mv;
        }
        if (v > alpha) {
            alpha = v;
            ttm = mv;
            if (v >= beta) {
                if (quiet) {
                    killer[ply] = mv;
                    quiets[nq++] = mv;
                    for (int k = 0; k < nq; k++)
                        for (int* hh : {hist + (quiets[k] & 4095), ct + pieceOn(s, quiets[k] & 63) * 64 + (quiets[k] >> 6 & 63)})
                            *hh += (k < nq - 1 ? -depth : depth) * depth - *hh * depth * depth / 16384;
                }
                break;
            }
        }
        if (quiet) quiets[nq++] = mv;
    }
    if (!legal && !qs) return chk ? ply - MATE : 0;
    if (!qs && !chk && (!ttm || pieceOn(s, ttm >> 6 & 63) > 5) && (best < beta || best > se) && (best > alpha0 || best < se))
        for (int* c : {c1, c2}) *c += (clamp(best - se, -77, 77) * 256 - *c) * min(depth * depth + 2, 62) / 582;
    e = TTE(h, best, ttm, max(depth, 0), best >= beta ? 1 : best > alpha0 ? 0 : 2, raw);
    return best;
}

string mvStr(int m, int fl) {
    string r;
    for (int sq : {m & 63, m >> 6 & 63}) sq ^= fl * 56, r += char(97 + sq % 8), r += char(49 + sq / 8);
    if (m >> 12) r += "?nbrq"[m >> 12];
    return r;
}

int go(Pos& s, long soft) {
    startT = nowMs();
    stopped = 0;
    nodes = 0;
    int score = 0, best = 0;
    // helpers are started from a separate thread so the main search begins at once (starting 255 threads one by one
    // took longer than a fast move's time limit on Windows, ROADMAP G.5), and stop being started once the move is done
    jthread th[999], sp([&] {
        for (int i = 1; i < nThreads && !stopped; i++)
            th[i] = jthread([&] {
                for (int d = 1; d < 64 && !stopped; d++) search(s, -INF, INF, d, 0, 0);
            });
    });
    for (int d = 1; d < 64; d++) {
        int delta = 21, a = d > 3 ? score - delta : -INF, b = d > 3 ? score + delta : INF;
        for (;;) {
            int v = search(s, a, b, d, 0, 0);
            if (stopped) break;
            if (v <= a)
                a = v - delta;
            else if (v >= b)
                b = v + delta;
            else {
                score = v;
                break;
            }
            delta *= 2;
        }
        if (rootBest) best = rootBest;
        if (stopped) break;
        cout << "info depth " << d << " score cp " << score << endl;
#ifdef DEV
        cout << "info nodes " << nodes << " pv " << mvStr(best, s.fl) << endl;
#endif
        if (nowMs() - startT > soft) break;
    }
    stopped = 1;
    return best;
}

// ---------------------------------------------------------------- UCI
int main() {
    for (int q = 0; q < 4096; q++) {
        int a = q / 64, b = q % 64, x = a % 8 - b % 8, y = a / 8 - b / 8;
        LN[a][x == y ? 0 : x == -y ? 1 : x ? y ? 4 : 3 : 2] |= U(a != b) << b;
    }
    for (int q = 0; q < 64; q++)
        KT[q] = attacks(4, q, ~0ULL);
    while (!(tt = (TTE*)calloc(TTN, 16))) TTN /= 2;
    Pos pos;
    string line;
    // Two front ends over the same engine (search, evaluation, time use are identical):
    // default = both 4K builds (mini, tcec): the TCEC 4k rules' UCI subset only (uci, isready, position startpos moves,
    //   go [wtime btime winc binc], quit); anything else, including empty lines, is ignored.
    // OB = test builds and the Windows release exes: adds position fen, options Threads and Hash, movetime,
    //   go infinite + stop, and accepts ucinewgame (no-op, as in the 4K builds).
    // Moves are parsed directly in both (checked identical to legal-move matching, ROADMAP G.2).
#ifdef OB
    thread([] {
        string l;
        while (getline(cin, l))
            if (l == "isready")
                cout << "readyok" << endl;
            else {
                lock_guard g(QM);
                Q.push_back(l);
                QC.notify_one();
            }
        lock_guard g(QM);
        Q.push_back("quit");
        QC.notify_one();
    }).detach();
    while (readLine(line)) {
#else
    while (getline(cin, line)) {
#endif
        istringstream in(line);
        string tok;
        in >> tok;
        if (tok == "uci")
            cout <<
#ifdef OB
                "id name Stilpo\noption name Threads type spin default 1 min 1 max 999\n"
                "option name Hash type spin default 64 min 1 max 262144\n"
#endif
                "uciok" << endl;
#ifdef OB
        else if (tok == "setoption") {
            in >> tok >> tok;
            if (tok[0] == 'T') in >> tok >> nThreads;
            if (tok[0] == 'H') {  // Hash in MiB -> largest power-of-two entry count that fits
                long mb;
                in >> tok >> mb;
                free(tt);
                for (TTN = 1; TTN * 32 <= (U)mb << 20;) TTN *= 2;
                while (!(tt = (TTE*)calloc(TTN, 16))) TTN /= 2;
            }
        }
#endif
        else if (tok == "isready")
            cout << "readyok" << endl;
        else if (tok == "position") {
            gameLen = 0;
            in >> tok;
#ifdef OB
            pos = Pos();
            istringstream sp("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0");
            istream& fs = tok == "fen" ? in : sp;
            string fen, side, cas, ep;
            fs >> fen >> side >> cas >> ep >> pos.fifty >> tok;
            int sq = 56;
            for (char ch : fen)
                if (ch < 58) sq += ch < 48 ? -16 : ch - 48;
                else pos.c[ch > 90] |= 1ULL << sq, pos.p[string("pnbrqk").find(ch | 32)] |= 1ULL << sq++;
            for (char ch : cas)
                if (ch > 64) pos.cr |= 1ULL << (ch > 90) * 56 + ch % 4 / 3 * 7;
            if (ep[1]) pos.ep = 1ULL << ep[0] + 8 * ep[1] - 489;
            if (side == "b") flip(pos);
#else
            pos = Pos{{65535, 65535ULL << 48}, {}, 0, 0x8100000000000081};
            U b[] = {0xFF00, 66, 36, 129, 8, 16};
            for (int i = 0; i < 6; i++) pos.p[i] = b[i] | byteswap(b[i]);
#endif
            in >> tok;  // "moves"
            while (in >> tok) {
                H[gameLen++] = hashPos(pos);
                make(pos, (tok[0] + tok[1] * 8 - 489 ^ pos.fl * 56) | (tok[2] + tok[3] * 8 - 489 ^ pos.fl * 56) << 6 | int(string("nbrq").find(tok[4]) + 1) << 12);
            }
        } else if (tok == "go") {
#ifdef OB
            long t = 1e9, inc = 0, mt = 0;
            while (in >> tok) {
                long v;
                in >> v;
                if (tok[0] == "wb"[pos.fl]) tok[1] == 't' ? t = v : inc = v;
                if (tok[4] == 't') mt = v;
#ifdef DEV
                if (tok == "nodes") maxNodes = v, mt = 1e9;
#endif
            }
            if (mt)
                hardT = mt - 20, mt = hardT;
            else
                hardT = t / 4 + inc, mt = t / 36 + inc / 2;
            hardT = max(hardT, 1L);
#else
            long t[4]{99999, 99999};  // bare "go": a finite search, since the 4K build does not read "stop"
            for (long& v : t) in >> tok >> v;
            hardT = max(t[pos.fl] / 4 + t[pos.fl + 2], 1L);
            long mt = t[pos.fl] / 36 + t[pos.fl + 2] / 2;
#endif
            int b = go(pos, mt);
            cout << "bestmove " << mvStr(b, pos.fl) << endl;
        }
#ifdef TRACE
        else if (tok == "trace") evaluate(pos);
#endif
#ifdef PERFT
        else if (tok == "perft") {
            int d;
            in >> d;
            function<long(Pos&, int)> pf = [&](Pos& s, int d) -> long {
                if (!d) return 1;
                int m[256], n = gen(s, m, 0);
                long r = 0;
                for (int i = 0; i < n; i++) {
                    Pos c = s;
                    if (make(c, m[i])) r += pf(c, d - 1);
                }
                return r;
            };
            cout << pf(pos, d) << endl;
        }
#endif
        else if (tok == "quit")
            break;
    }
}
