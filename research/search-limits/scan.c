/* Reads every text of the collection by every rule of plan.md and scores each reading for language.
 *
 * scan WORKDIR OUT --copy N      0 = the texts as they stand, 1.. = null copy with that seed
 *                 --rules real|control
 *                 --families LWPKG    default all
 *                 --folds 01234       which folds to score (models always come from the other folds)
 *                 --plants R          plants per rule and cell (null copies only)
 *                 --threads T
 *
 * Units are letters (28 values) or words (vocabulary numbers). "Fold" is the split by related groups.
 */
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef int32_t i32; typedef uint32_t u32; typedef uint64_t u64; typedef uint8_t u8;
#define A 28
#define F 5
#define A2 784
#define A3 21952
#define A4 614656
#define A5 17210368
#define NC 7            /* parts of the null mixture */
#define MAXGAP 12       /* word pairs at up to this distance have their own null */
#define WCAP_L 120      /* units read along a growing chain */
#define WCAP_W 60
#ifndef BACK
#define BACK 5.          /* weight of the shorter context in the letter model, orders 6 to 8 */
#endif
#ifndef BABSHARE
#define BABSHARE .5     /* share of the model from the Bab alone when the text is his */
#endif
#ifndef GATE_L
#define GATE_L 9.0
#endif
#ifndef GATE_W
#define GATE_W 8.0
#endif
#ifndef FLOOR_L
#define FLOOR_L .14     /* share of the local letters in the language model */
#endif
#ifndef FLOOR_W
#define FLOOR_W .15
#endif
#ifndef SHARE_W
#define SHARE_W .45     /* word pairs and triples; the rest goes to the classes */
#endif
#define SHARE .02
#define DRIFT 6
#define KEEP 14.0       /* stretches written out */
#define NFAM 8
static const char *FAM[NFAM] = {"L", "W", "Pl", "Pw", "Kl", "Kw", "Gl", "Gw"};

static u64 mix64(u64 x) { x ^= x >> 31; x *= 0x9E3779B97F4A7C15ULL; x ^= x >> 29; x *= 0xBF58476D1CE4E5B9ULL; return x ^ x >> 32; }
typedef struct { u64 s; } Rng;
static u64 rnd(Rng *r) { r->s += 0x9E3779B97F4A7C15ULL; return mix64(r->s ^ r->s >> 13); }
static double unif(Rng *r) { return (rnd(r) >> 11) * (1.0 / 9007199254740992.0); }
static long below(Rng *r, long n) { return (long)(unif(r) * n); }
static void *xcalloc(size_t n, size_t s) { void *p = calloc(n, s); if (!p) { fprintf(stderr, "out of memory\n"); exit(1); } return p; }

/* ---------- corpus ---------- */
static int nt, nw, nv, np_, nvs;
static i32 *oword, *form, *tstart, *tpara, *pstart, *persian, *tverse, *vstart, *fold, *author, *group, *spellat;
static u8 *spell; static i32 *letterat;   /* letters before each word, through the collection */
static i32 *rd(FILE *f, long n) { i32 *p = xcalloc(n + 1, 4); if (fread(p, 4, n, f) != (size_t)n) exit(2); return p; }
static int nverses(int t) { int k = tverse[t + 1] - tverse[t] - 1; return k > 0 ? k : 0; }
static void load(const char *path) {
    FILE *f = fopen(path, "rb"); i32 h[6];
    if (!f || fread(h, 4, 6, f) != 6) exit(2);
    nt = h[0]; nw = h[1]; nv = h[2]; np_ = h[3]; nvs = h[4];
    oword = rd(f, nw); form = rd(f, nw); tstart = rd(f, nt + 1); tpara = rd(f, nt + 1); pstart = rd(f, np_ + 1);
    persian = rd(f, np_); tverse = rd(f, nt + 1); vstart = rd(f, nvs + 1); fold = rd(f, nt); author = rd(f, nt);
    group = rd(f, nt); spellat = rd(f, nv + 1); spell = xcalloc(h[5], 1);
    if (fread(spell, 1, h[5], f) != (size_t)h[5]) exit(2);
    fclose(f);
    letterat = xcalloc(nw + 1, 4); for (int i = 0; i < nw; i++) letterat[i + 1] = letterat[i] + spellat[oword[i] + 1] - spellat[oword[i]];
}

/* ---------- language models, from the running text of the other folds ---------- */
typedef struct { u64 k; u32 n, t; } Cell;
typedef struct { Cell *c; u64 mask; } Hash;
static Hash mkhash(int bits) { Hash h = {xcalloc(1UL << bits, sizeof(Cell)), (1UL << bits) - 1}; return h; }
static inline Cell *cell(const Hash *h, u64 k) { u64 i = mix64(k) & h->mask; while (h->c[i].k && h->c[i].k != k) i = (i + 1) & h->mask; return &h->c[i]; }

static float *LP[2*F][6];         /* letters: Witten-Bell probability by order 1..5 */
static u32 *L5n[2*F]; static u8 *L5t[2*F];
static Hash LH[2*F], WH[F];       /* letters: orders 6..8; words: pairs and triples */
static float *W1[F]; static u32 *Wn[F], *Wt[F];
#define K 256
static u8 *cls[F]; static float *C1[F], *C2[F], *C3[F], *CW[F];   /* word classes from classes.c */

static void wb(u32 *cnt, int order, float **out) {  /* out[1..order] */
    long size = 1; for (int i = 0; i < order; i++) size *= A;
    u32 *tab[7]; tab[order] = cnt;
    for (int o = order - 1; o >= 1; o--) {
        long s = size; for (int i = o; i < order; i++) s /= A;
        tab[o] = xcalloc(s, 4);
        for (int c = 0; c < A; c++) for (long i = 0; i < s; i++) tab[o][i] += tab[o + 1][c * s + i];
    }
    double tot = 0; for (int c = 0; c < A; c++) tot += tab[1][c];
    for (int c = 0; c < A; c++) out[1][c] = (tab[1][c] + 1) / (tot + A);
    long s = A;
    for (int o = 2; o <= order; o++) {
        long low = s; s *= A;
        for (long i = 0; i < s; i += A) {
            u32 n = 0, t = 0; for (int c = 0; c < A; c++) { n += tab[o][i + c]; t += tab[o][i + c] > 0; }
            float *b = out[o - 1] + i % low;
            if (!n) memcpy(out[o] + i, b, A * sizeof(float));
            else for (int c = 0; c < A; c++) out[o][i + c] = (tab[o][i + c] + t * b[c]) / (float)(n + t);
        }
    }
    for (int o = 1; o < order; o++) free(tab[o]);
}

/* letters: model f from all texts of the other folds, model F + f from those of the Bab alone */
static void *train_letters(void *arg) {
    const int f = (int)(long)arg, g = f % F; long s = 1;
    for (int o = 1; o <= 5; o++) { s *= A; LP[f][o] = xcalloc(s, 4); }
    L5n[f] = xcalloc(A5, 4); L5t[f] = xcalloc(A5, 1); LH[f] = mkhash(f < F ? 26 : 25);
    for (int t = 0; t < nt; t++) if (fold[t] != g && (f < F || !author[t])) {
        u64 h = 0; int n = 0;
        for (int w = tstart[t]; w < tstart[t + 1]; w++) {
            const int x = oword[w];
            for (int j = spellat[x]; j < spellat[x + 1]; j++) {
                h = h << 5 | spell[j]; n++;
                if (n >= 5) { long i = 0; for (int q = 4; q >= 0; q--) i = i * A + (h >> 5 * q & 31); L5n[f][i]++; }
                for (int o = 6; o <= 8 && o <= n; o++) {
                    u64 k = 1ULL << 5 * o | (h & ((1ULL << 5 * o) - 1)); Cell *c = cell(&LH[f], k);
                    if (!c->k) {
                        c->k = k; u64 up = k >> 5;
                        if (o > 6) cell(&LH[f], up)->t++;
                        else { long i = 0; for (int q = 4; q >= 0; q--) i = i * A + (up >> 5 * q & 31); L5t[f][i]++; }
                    }
                    c->n++;
                }
            }
        }
    }
    wb(L5n[f], 5, LP[f]);
    return NULL;
}

static void *train(void *arg) {
    int f = (int)(long)arg;
    WH[f] = mkhash(25);
    W1[f] = xcalloc(nv, 4); Wn[f] = xcalloc(nv, 4); Wt[f] = xcalloc(nv, 4);
    long total = 0;
    for (int t = 0; t < nt; t++) if (fold[t] != f) {
        for (int w = tstart[t]; w < tstart[t + 1]; w++) {
            int x = oword[w]; Wn[f][x]++; total++;
            if (w > tstart[t]) {
                int y = oword[w - 1]; Cell *c = cell(&WH[f], 1ULL << 40 | (u64)y << 20 | x);
                if (!c->k) { c->k = 1ULL << 40 | (u64)y << 20 | x; Wt[f][y]++; } c->n++;
                if (w > tstart[t] + 1) {
                    u64 k = 1ULL << 62 | (u64)oword[w - 2] << 40 | (u64)y << 20 | x; c = cell(&WH[f], k);
                    if (!c->k) { c->k = k; cell(&WH[f], 1ULL << 40 | (u64)oword[w - 2] << 20 | y)->t++; } c->n++;
                }
            }
        }
    }
    for (int i = 0; i < nv; i++) W1[f][i] = (Wn[f][i] + .5f) / (total + 1.f);
    /* classes: Witten-Bell over one, two and three */
    u32 *n3 = xcalloc(K * K * K, 4), *n2 = xcalloc(K * K, 4), *n1 = xcalloc(K, 4); const u8 *c = cls[f];
    C1[f] = xcalloc(K, 4); C2[f] = xcalloc(K * K, 4); C3[f] = xcalloc(K * K * K, 4); CW[f] = xcalloc(K, 4);
    for (int t = 0; t < nt; t++) if (fold[t] != f) for (int w = tstart[t]; w < tstart[t + 1]; w++) {
        int x = c[oword[w]]; n1[x]++; if (w > tstart[t]) n2[c[oword[w - 1]] * K + x]++; if (w > tstart[t] + 1) n3[(c[oword[w - 2]] * K + c[oword[w - 1]]) * K + x]++;
    }
    for (int i = 0; i < nv; i++) CW[f][c[i]] += W1[f][i];
    for (int i = 0; i < K; i++) C1[f][i] = (n1[i] + 1.f) / (total + K);
    for (int o = 2; o <= 3; o++) {
        u32 *tab = o == 2 ? n2 : n3; float *res = o == 2 ? C2[f] : C3[f]; long rows = o == 2 ? K : K * K;
        for (long i = 0; i < rows; i++) {
            u32 n = 0, t = 0; for (int x = 0; x < K; x++) { n += tab[i * K + x]; t += tab[i * K + x] > 0; }
            const float *b = o == 2 ? C1[f] : C2[f] + i % K * K;
            for (int x = 0; x < K; x++) res[i * K + x] = n ? (tab[i * K + x] + t * b[x]) / (float)(n + t) : b[x];
        }
    }
    free(n1); free(n2); free(n3);
    return NULL;
}

/* probability of letter hist[0] after hist[1..d]; packed history h holds the newest letter lowest */
static double letter_p(int f, u64 h, int d) {
    int o = d + 1 < 5 ? d + 1 : 5; long i = 0;
    for (int q = o - 1; q >= 0; q--) i = i * A + (h >> 5 * q & 31);
    double p = LP[f][o][i];
    for (o = 6; o <= 8 && o <= d + 1; o++) {
        double n, t;
        if (o == 6) { long j = 0; for (int q = 5; q >= 1; q--) j = j * A + (h >> 5 * q & 31); n = L5n[f][j]; t = L5t[f][j]; }
        else { u64 k = 1ULL << 5 * (o - 1) | (h >> 5 & ((1ULL << 5 * (o - 1)) - 1)); Cell *c = cell(&LH[f], k); n = c->n; t = c->t; }
        if (!n) break;
        Cell *c = cell(&LH[f], 1ULL << 5 * o | (h & ((1ULL << 5 * o) - 1)));
        p = (c->n + BACK * t * p) / (n + BACK * t);
    }
    return p;
}
static inline double pair_p(int f, int y, int x, double base) {
    double n = Wn[f][y]; if (!n) return base;
    return (cell(&WH[f], 1ULL << 40 | (u64)y << 20 | x)->n + Wt[f][y] * base) / (n + Wt[f][y]);
}
static double triple_p(int f, int z, int y, int x, double base) {
    double p = pair_p(f, y, x, base); Cell *c = cell(&WH[f], 1ULL << 40 | (u64)z << 20 | y);
    if (!c->n || !c->t) return p;
    return (cell(&WH[f], 1ULL << 62 | (u64)z << 40 | (u64)y << 20 | x)->n + c->t * p) / (double)(c->n + c->t);
}

/* ---------- one copy of the collection, forward and reversed ---------- */
typedef struct { int n; u8 *x; float *own; float uni[A]; int m; i32 *w; float *wown; i32 *at; } Txt;   /* at: first letter of each word */
typedef struct { Txt *t; i32 *word, *from; i32 *para; } Copy;   /* t[text*2 + reversed]; from: place of each word in the collection */

#define BLOCK 1024
static void own_letters(Txt *t) {
    double c[A]; for (int i = 0; i < A; i++) c[i] = .5;
    for (int i = 0; i < t->n; i++) c[t->x[i]]++;
    for (int i = 0; i < A; i++) t->uni[i] = c[i] / (t->n + .5 * A);
    int nb = t->n / BLOCK + 1; u32 *b = xcalloc((nb + 2) * A, 4);
    for (int i = 0; i < t->n; i++) b[(i / BLOCK + 1) * A + t->x[i]]++;
    for (int k = 0; k < nb; k++) {
        double n = 0; for (int i = 0; i < 3 * A; i++) n += b[k * A + i];
        float p[A]; for (int i = 0; i < A; i++) p[i] = (b[k * A + i] + b[(k + 1) * A + i] + b[(k + 2) * A + i] + 50 * t->uni[i]) / (n + 50);
        for (int i = k * BLOCK; i < (k + 1) * BLOCK && i < t->n; i++) t->own[i] = p[t->x[i]];
    }
    free(b);
}
static void own_words(Txt *t, u32 *tmp) {
    for (int i = 0; i < t->m; i++) tmp[t->w[i]]++;
    for (int i = 0; i < t->m; i++) t->wown[i] = tmp[t->w[i]] / (float)t->m;
    for (int i = 0; i < t->m; i++) tmp[t->w[i]] = 0;
}
static void fill(Txt *t, const i32 *w, int m) {     /* forward text from words */
    t->m = m; t->w = malloc(4L * m + 4); memcpy(t->w, w, 4L * m); t->wown = malloc(4L * m + 4);
    t->n = 0; for (int i = 0; i < m; i++) t->n += spellat[w[i] + 1] - spellat[w[i]];
    t->x = malloc(t->n + 1); t->own = malloc(4L * t->n + 4);
    t->at = malloc(4L * m + 4); t->at[0] = 0;
    int n = 0; for (int i = 0; i < m; i++) { for (int j = spellat[w[i]]; j < spellat[w[i] + 1]; j++) t->x[n++] = spell[j]; t->at[i + 1] = n; }
}
static void flip(const Txt *a, Txt *b) {
    *b = *a; b->x = malloc(a->n + 1); b->own = malloc(4L * a->n + 4); b->w = malloc(4L * a->m + 4); b->wown = malloc(4L * a->m + 4);
    for (int i = 0; i < a->n; i++) { b->x[i] = a->x[a->n - 1 - i]; b->own[i] = a->own[a->n - 1 - i]; }
    for (int i = 0; i < a->m; i++) { b->w[i] = a->w[a->m - 1 - i]; b->wown[i] = a->wown[a->m - 1 - i]; }
}
static void drop(Txt *t) { free(t->x); free(t->own); free(t->w); free(t->wown); }

/* Null copy. Short phrases of 2 to 12 words, cut where the words say so, change places inside groups of at
 * least three phrases. The new order depends only on the words of the phrase, so a refrain that recurs is cut
 * and rearranged in the same way each time and keeps its period. */
typedef struct { u64 key; int a, b; } Piece;
static int bykey(const void *p, const void *q) { const Piece *x = p, *y = q; return x->key < y->key ? -1 : x->key > y->key ? 1 : x->a - y->a; }
static void rearrange(const i32 *in, i32 *from, int first, int n, u64 seed) {
    Piece *g = malloc(sizeof(Piece) * 16); int k = 0, a = 0, o = 0;
    for (int i = 1; i <= n; i++) {
        u64 h = i < n ? mix64(((u64)in[i - 1] << 24 | in[i]) + 77) : 0;
        if (i < n && !(i - a >= 2 && (h % 6 == 0 || i - a >= 12))) continue;
        u64 key = seed; for (int j = a; j < i; j++) key = mix64(key * 31 + in[j] + 1);
        g[k++] = (Piece){key, a, i}; a = i;
        if (i == n || k == 12 || (k >= 3 && (h >> 20) % 3 == 0)) {
            qsort(g, k, sizeof(Piece), bykey);
            for (int q = 0; q < k; q++) for (int j = g[q].a; j < g[q].b; j++) from[o++] = first + j;
            k = 0;
        }
    }
    free(g);
}
/* The same for paragraphs or verses, for the P family: whole units change places in groups of 3 to 12. */
static void rearrange_units(const i32 *in, i32 *from, const i32 *cut, i32 *newcut, int n, u64 seed) {
    Piece *g = malloc(sizeof(Piece) * 16); int k = 0; i32 o = cut[0]; newcut[0] = o;
    for (int i = 0; i < n; i++) {
        u64 key = seed; for (int j = cut[i]; j < cut[i + 1]; j++) key = mix64(key * 31 + in[j] + 1);
        g[k++] = (Piece){key, cut[i], cut[i + 1]};
        if (i == n - 1 || k == 12 || (k >= 3 && mix64(in[cut[i]] * 7919ULL + 5) % 3 == 0)) {
            qsort(g, k, sizeof(Piece), bykey);
            for (int q = 0; q < k; q++) { for (int j = g[q].a; j < g[q].b; j++) from[o++] = j; newcut[i - k + q + 2] = o; }
            k = 0;
        }
    }
    free(g);
}
static int THREADS = 10;
static Copy cur, curP, curV;     /* running text; paragraph units; verse units */
static void build(Copy *c) {
    c->t = xcalloc(2 * nt, sizeof(Txt)); u32 *tmp = xcalloc(nv, 4);
    for (int t = 0; t < nt; t++) {
        fill(&c->t[2 * t], c->word + tstart[t], tstart[t + 1] - tstart[t]);
        own_letters(&c->t[2 * t]); own_words(&c->t[2 * t], tmp); flip(&c->t[2 * t], &c->t[2 * t + 1]);
    }
    free(tmp);
}
static void make_copies(int seed) {
    Copy *all[3] = {&cur, &curP, &curV};
    for (int c = 0; c < 3; c++) { all[c]->word = xcalloc(nw, 4); all[c]->from = xcalloc(nw, 4); for (int i = 0; i < nw; i++) all[c]->from[i] = i; }
    curP.para = xcalloc(np_ + 1, 4); curV.para = xcalloc(nvs + 1, 4);
    memcpy(curP.para, pstart, 4L * (np_ + 1)); memcpy(curV.para, vstart, 4L * (nvs + 1));
    u64 s = mix64(seed * 1000003ULL + 11);
    if (seed) for (int t = 0; t < nt; t++) {
        rearrange(oword + tstart[t], cur.from + tstart[t], tstart[t], tstart[t + 1] - tstart[t], s);
        rearrange_units(oword, curP.from, pstart + tpara[t], curP.para + tpara[t], tpara[t + 1] - tpara[t], s);
        if (nverses(t)) rearrange_units(oword, curV.from, vstart + tverse[t], curV.para + tverse[t], nverses(t), s);
    }
    for (int c = 0; c < 3; c++) { for (int i = 0; i < nw; i++) all[c]->word[i] = oword[all[c]->from[i]]; build(all[c]); }
}

/* word pairs at distance 1..MAXGAP in this copy, counts by fold */
typedef struct { u64 k; u32 n[F]; } GCell;
static GCell *gap[MAXGAP + 1]; static const u64 GMASK = (1 << 23) - 1;
static float *GC[MAXGAP + 1][F];   /* lift of a class pair at this distance, left word first */
static GCell *gcell(int d, u64 k) { u64 i = mix64(k) & GMASK; GCell *g = gap[d]; while (g[i].k && g[i].k != k) i = (i + 1) & GMASK; return g + i; }
static void *count_gap(void *arg) {
    int d = (int)(long)arg; gap[d] = xcalloc(GMASK + 1, sizeof(GCell));
    for (int t = 0; t < nt; t++) for (int i = tstart[t] + d; i < tstart[t + 1]; i++) {
        u64 k = 1ULL << 40 | (u64)cur.word[i - d] << 20 | cur.word[i]; GCell *g = gcell(d, k); g->k = k; g->n[fold[t]]++;
    }
    /* the same for word classes */
    for (int f = 0; f < F; f++) {
        u32 *n = xcalloc(K * K, 4); const u8 *c = cls[f]; float *g = GC[d][f] = xcalloc(K * K, 4);
        for (int t = 0; t < nt; t++) if (fold[t] != f) for (int i = tstart[t] + d; i < tstart[t + 1]; i++) n[c[cur.word[i - d]] * K + c[cur.word[i]]]++;
        double left[K] = {0}, right[K] = {0}, all = 0; for (int i = 0; i < K * K; i++) { left[i / K] += n[i]; right[i % K] += n[i]; all += n[i]; }
        for (int i = 0; i < K * K; i++) g[i] = (n[i] + 5 * right[i % K] / all) * all / ((left[i / K] + 5) * (right[i % K] + 1e-9));
        free(n);
    }
    return NULL;
}
static double gap_p(int f, int d, int prev, int x, double own) {   /* d < 0: prev stands to the right of x */
    u64 k = d > 0 ? 1ULL << 40 | (u64)prev << 20 | x : 1ULL << 40 | (u64)x << 20 | prev; GCell *g = gcell(abs(d), k);
    double c = 0; if (g->k) for (int j = 0; j < F; j++) if (j != f) c += g->n[j];
    return (c + 30 * own) / (Wn[f][prev] + 30.);
}

/* how much likelier v is with prev at distance d (d < 0: prev to its right) than by itself */
static double gap_lift(int f, int d, int prev, int v) {
    const int a = cls[f][prev], b = cls[f][v];
    return SHARE_W * gap_p(f, d, prev, v, W1[f][v]) / W1[f][v] + (1 - SHARE_W) * (d > 0 ? GC[d][f][a * K + b] : GC[-d][f][b * K + a]);
}

/* ---------- rules ---------- */
typedef struct {
    int fam, unit, rev;      /* unit 0 letters, 1 words; rev: read backward */
    int kind;                /* 0 cycle of steps, 1 growing steps, 2 paragraph units */
    int m; i32 step[200];    /* steps; a growing rule lists all it can use */
    i32 pre[201]; long sum;  /* running sums */
    int phases, order;       /* null tables */
    int n, end, diag, verse; /* paragraph rules */
    char name[40];
} Rule;
static Rule *rules; static int nr;
static void add(Rule r) {
    for (int rev = 0; rev < 2; rev++) {
        r.rev = rev; r.pre[0] = 0; for (int i = 0; i < r.m; i++) r.pre[i + 1] = r.pre[i] + r.step[i];
        r.sum = r.m ? r.pre[r.m] : 0;
        rules = realloc(rules, sizeof(Rule) * (nr + 1)); rules[nr++] = r;
    }
}
static int wants(const char *fams, char c) { return !fams || strchr(fams, c); }
static void make_rules(int control, const char *fams) {
    if (wants(fams, 'L')) for (int k = control ? 401 : 2; k <= (control ? 799 : 400); k++) {
        Rule r = {.fam = 0, .unit = 0, .kind = 0, .m = 1, .step = {k}, .phases = 1, .order = 4}; sprintf(r.name, "every %d", k); add(r);
    }
    if (wants(fams, 'W')) for (int k = control ? 121 : 2; k <= (control ? 239 : 120); k++) {
        Rule r = {.fam = 1, .unit = 1, .kind = 0, .m = 1, .step = {k}, .phases = 1}; sprintf(r.name, "every %d", k); add(r);
    }
    if (wants(fams, 'P')) for (int unit = 0; unit < 2; unit++) for (int verse = 0; verse < 2; verse++) for (int end = 0; end < 2; end++) {
        for (int n = 1; n <= 19; n++) {
            Rule r = {.fam = 2 + unit, .unit = unit, .kind = 2, .phases = 1, .order = 3, .n = control ? n + 19 : n, .end = end, .verse = verse};
            sprintf(r.name, "%s %d%s", verse ? "verse" : "paragraph", r.n, end ? " from the end" : ""); add(r);
        }
        Rule r = {.fam = 2 + unit, .unit = unit, .kind = 2, .phases = 1, .order = 3, .n = control ? 5 : 0, .diag = 1, .end = end, .verse = verse};
        sprintf(r.name, "%s diagonal%s%s", verse ? "verse" : "paragraph", control ? " +5" : "", end ? " from the end" : ""); add(r);
    }
    static const struct { const char *name; int m; int s[4]; } key[10] = {
        {"bab", 3, {2, 1, 2}}, {"baha", 4, {2, 5, 1, 1}}, {"ali", 3, {70, 30, 10}}, {"muhammad", 4, {40, 8, 40, 4}},
        {"vahid", 4, {6, 1, 8, 4}}, {"hayy", 2, {8, 10}}, {"qayyum", 4, {100, 10, 6, 40}}, {"allah", 4, {1, 30, 30, 5}},
        {"huva", 2, {5, 6}}, {"husayn", 4, {8, 60, 10, 50}}};
    if (wants(fams, 'K')) for (int unit = 0; unit < 2; unit++) for (int k = 0; k < 10; k++) {
        Rule r = {.fam = 4 + unit, .unit = unit, .kind = 0, .m = key[k].m, .phases = key[k].m, .order = 4};
        for (int i = 0; i < r.m; i++) r.step[i] = key[k].s[i] + control;
        sprintf(r.name, "key %s%s", key[k].name, control ? " +1" : ""); add(r);
    }
    if (wants(fams, 'G')) for (int unit = 0; unit < 2; unit++) {
        int cap = unit ? WCAP_W : WCAP_L;
        static const char *nm[2][5] = {{"1,2,3", "1,3,5", "1,4,9", "19,38,57", "9,18,27"}, {"5,6,7", "9,11,13", "4,7,12", "17,34,51", "11,22,33"}};
        for (int g = 0; g < 5; g++) {
            Rule r = {.fam = 6 + unit, .unit = unit, .kind = 1, .m = cap - 1, .phases = 30, .order = 3};
            for (int i = 0; i < r.m; i++) {
                int j = i + 1;
                r.step[i] = control ? (g == 0 ? j + 4 : g == 1 ? 2 * j + 7 : g == 2 ? j * j + 3 : g == 3 ? 17 * j : 11 * j)
                                    : (g == 0 ? j : g == 1 ? 2 * j - 1 : g == 2 ? j * j : g == 3 ? 19 * j : 9 * j);
            }
            sprintf(r.name, "steps %s", nm[control][g]); add(r);
        }
        Rule r = {.fam = 6 + unit, .unit = unit, .kind = 0, .m = control ? 17 : 19, .order = 3};
        r.phases = r.m; for (int i = 0; i < r.m; i++) r.step[i] = i + 1;
        sprintf(r.name, "steps 1 to %d and again", r.m); add(r);
        Rule q = {.fam = 6 + unit, .unit = unit, .kind = 0, .m = 28, .phases = 28, .order = 3};
        for (int i = 0; i < 28; i++) q.step[i] = (i < 9 ? i + 1 : i < 18 ? 10 * (i - 8) : i < 27 ? 100 * (i - 17) : 1000) + control;
        sprintf(q.name, "abjad values in order%s", control ? " +1" : ""); add(q);
    }
}

/* ---------- null tables for the letters of one rule, from the same rule in the other folds ---------- */
typedef struct { float *s[F]; int order; long size; } Null;   /* s[f][phase*size + index] */
typedef struct { GCell *c; u64 mask; u32 *uni[F]; double tot[F]; } PNull;
static void null_letters(const Rule *r, Null *z) {
    z->order = r->order; z->size = r->order == 4 ? A4 : A3;
    long all = z->size * r->phases; u32 *cnt[F];
    for (int f = 0; f < F; f++) cnt[f] = xcalloc(all, 4);
    for (int ph = 0; ph < r->phases; ph++) {
        /* distances back to the last units read, when the unit now read has this phase */
        long d1, d2, d3;
        if (r->kind == 0) { int m = r->m; d1 = r->step[(ph + m - 1) % m]; d2 = d1 + r->step[(ph + 2 * m - 2) % m]; d3 = d2 + r->step[(ph + 3 * m - 3) % m]; }
        else { if (ph < 2) continue; d1 = r->step[ph - 1]; d2 = d1 + r->step[ph - 2]; d3 = 0; }
        for (int t = 0; t < nt; t++) {
            const Txt *x = &cur.t[2 * t + r->rev]; u32 *c = cnt[fold[t]] + ph * z->size; const u8 *b = x->x;
            if (r->order == 4) for (long i = d3; i < x->n; i++) c[((b[i - d3] * A + b[i - d2]) * A + b[i - d1]) * A + b[i]]++;
            else for (long i = d2; i < x->n; i++) c[(b[i - d2] * A + b[i - d1]) * A + b[i]]++;
        }
    }
    for (int f = 0; f < F; f++) z->s[f] = malloc(4L * all);
    u32 *sum = xcalloc(all, 4); for (int f = 0; f < F; f++) for (long i = 0; i < all; i++) sum[i] += cnt[f][i];
    u32 *c = malloc(4L * z->size); float *low[5]; low[1] = malloc(4 * A); low[2] = malloc(4 * A2); low[3] = malloc(4 * A3);
    for (int f = 0; f < F; f++) for (int ph = 0; ph < r->phases; ph++) {
        for (long i = 0; i < z->size; i++) c[i] = sum[ph * z->size + i] - cnt[f][ph * z->size + i];
        float *o[5] = {0, low[1], low[2], low[3], 0}; o[r->order] = z->s[f] + ph * z->size; wb(c, r->order, o);
    }
    free(c); free(sum); for (int i = 1; i < 4; i++) free(low[i]); for (int f = 0; f < F; f++) free(cnt[f]);
}

/* ---------- a stream in hand ---------- */
typedef struct {
    int cap, n; u8 *x; i32 *w; float *own; u8 *ph; i32 *pos;
} Stream;
static void room(Stream *s, int n) {
    if (n <= s->cap) return;
    s->cap = n + 1000; s->x = realloc(s->x, s->cap); s->w = realloc(s->w, 4L * s->cap); s->own = realloc(s->own, 4L * s->cap);
    s->ph = realloc(s->ph, s->cap); s->pos = realloc(s->pos, 4L * s->cap);
}
typedef struct { double score; int a, b, cls; double gate; } Hit;
enum { OPEN, REFRAIN, ALPHABET, LIST };
static const char *CLS[4] = {"open", "refrain", "alphabet", "list"};
static const u8 HIJ[A] = {0, 1, 4, 7, 25, 26, 10, 5, 15, 27, 21, 22, 23, 24, 11, 17, 19, 13, 20, 9, 12, 2, 3, 6, 8, 14, 16, 18};

#define SAME(p_, q_) (unit ? s->w[p_] == s->w[q_] : s->x[p_] == s->x[q_])
static void classify(Hit *best, int unit, const Txt *t, const Stream *s) {
    /* mechanical classes, fixed in plan.md */
    const int a = best->a, b = best->b, len = b - a;
    if (len > 1 && best->score > 0) {
        int up = 0, down = 0, beside = 0, far = 0, far_beside = 0, lad = 0, L = unit ? t->m : t->n;
        for (int i = a + 1; i < b; i++) {
            const int q = s->pos[i - 1], here = s->pos[i];
            if (unit) { int c = 0; for (int e = q - DRIFT; e <= q + DRIFT; e++) c |= e >= 0 && e < L && e != here && t->w[e] == s->w[i]; beside += c; if (abs(here - q) > DRIFT) { far++; far_beside += c; } }
            else {
                up += q + 1 < L && q + 1 != here && t->x[q + 1] == s->x[i]; down += q > 0 && q - 1 != here && t->x[q - 1] == s->x[i];
                int x = s->x[i], y = s->x[i - 1]; lad += x == y + 1 || x == y - 1 || HIJ[x] == HIJ[y] + 1 || HIJ[x] == HIJ[y] - 1;
            }
        }
        /* steps too short to leave a phrase of a refrain say nothing about it, so the longer ones decide, if there are enough */
        if (far >= 4 && far >= .25 * (len - 1)) { if (far_beside >= .5 * far) best->cls = REFRAIN; }
        else if (beside >= .5 * (len - 1)) best->cls = REFRAIN;
        if (up >= .5 * (len - 1) || down >= .5 * (len - 1)) best->cls = REFRAIN;
        for (int q = 1; q <= len / 2 && best->cls == OPEN; q++) { int c = 0; for (int i = a + q; i < b; i++) c += SAME(i, i - q); if (c >= .6 * (len - q)) best->cls = REFRAIN; }
        if (best->cls == OPEN && !unit) {
            u32 seen = 0; for (int i = a; i < b; i++) seen |= 1u << s->x[i];
            if (__builtin_popcount(seen) <= 5) best->cls = REFRAIN; else if (lad >= .5 * (len - 1)) best->cls = ALPHABET;
        }
        if (best->cls == OPEN && unit) {
            int distinct = 0, most = 0; for (int i = a; i < b; i++) { int q = a; while (q < i && s->w[q] != s->w[i]) q++; distinct += q == i; }
            for (int i = a; i < b; i++) {   /* same first two and same last letter */
                const u8 *p = spell + spellat[s->w[i]]; int lp = spellat[s->w[i] + 1] - spellat[s->w[i]], c = 0;
                for (int j = a; j < b; j++) { const u8 *q = spell + spellat[s->w[j]]; int lq = spellat[s->w[j] + 1] - spellat[s->w[j]]; c += lp > 1 && lq > 1 && p[0] == q[0] && p[1] == q[1] && p[lp - 1] == q[lq - 1]; }
                if (c > most) most = c;
            }
            int ends[A] = {0}, same = 0, full = 0;      /* endings of the words, a separately typed waw left out */
            for (int i = a; i < b; i++) { const int v = s->w[i], last = spell[spellat[v + 1] - 1]; if (spellat[v + 1] - spellat[v] == 1 && last == 5) continue; full++; int e = ++ends[last]; if (e > same) same = e; }
            if (2 * distinct < len) best->cls = REFRAIN; else if (most >= .5 * len || (full >= 4 && same >= .55 * full)) best->cls = LIST;
        }
    }
}

/* The full score of a stretch: language model against a mixture of dull explanations. The mixture moves its
 * weight to whichever part predicts best, so a refrain, an echo of the source or an alphabet pays for itself.
 * Parts: the same rule in other texts; the whole text's letters; the letters nearby; the source letter just
 * after, or just before, the last one read (a refrain read askew); a repeat inside the stream; an alphabet. */
static Hit full_letters(const Rule *r, const Null *z, const Txt *t, int f, int bab, const Stream *s, int lo, int hi) {
    static const double prior[NC] = {.35, .2, .25, .05, .05, .05, .05};
    double w[NC], cu[A], sum = 0; Hit best = {0, 0, 0, OPEN, 0}; memcpy(w, prior, sizeof w);
    const int unit = 0; int start = lo, depth = 0, match = -1; u64 h = 0;
    if (r->kind == 2) { for (int c = 0; c < A; c++) cu[c] = 5 * t->uni[c]; for (int i = 0; i < s->n; i++) cu[s->x[i]]++; for (int c = 0; c < A; c++) cu[c] /= s->n + 5; }
    for (int i = lo; i < hi; i++) {
        const int x = s->x[i], before = i ? s->pos[i - 1] : 0; const double loc = r->kind == 2 ? cu[x] : t->own[s->pos[i]], miss = .1 * loc;
        h = h << 5 | x; const double pT = (1 - FLOOR_L) * (bab ? (1 - BABSHARE) * letter_p(f, h, depth) + BABSHARE * letter_p(F + f, h, depth) : letter_p(f, h, depth)) + FLOOR_L * loc;
        double p[NC] = {loc, t->uni[x], loc, loc, loc, loc, loc};
        if (i >= r->order - 1 && (r->kind != 1 || s->ph[i] >= 2)) { long k = 0; for (int q = r->order - 1; q >= 0; q--) k = k * A + s->x[i - q]; p[0] = z->s[f][s->ph[i] * z->size + k]; }
        if (i) {
            /* the neighbour of the last letter, unless it is the letter now read */
            if (s->pos[i] != before + 1) p[3] = (before + 1 < t->n && t->x[before + 1] == x ? .9 : 0) + miss;
            if (s->pos[i] != before - 1) p[4] = (before > 0 && t->x[before - 1] == x ? .9 : 0) + miss;
            const int y = s->x[i - 1]; p[6] = .225 * ((x == y + 1) + (x == y - 1) + (HIJ[x] == HIJ[y] + 1) + (HIJ[x] == HIJ[y] - 1)) + miss;
        }
        if (match >= 0) p[5] = (s->x[match] == x ? .9 : 0) + miss;
        double m = 0; for (int j = 0; j < NC; j++) m += w[j] * p[j];
        sum += log(pT / m); depth++;
        for (int j = 0; j < NC; j++) w[j] = (1 - SHARE) * w[j] * p[j] / m + SHARE * prior[j];
        if (sum <= 0) { sum = 0; start = i; depth = 1; memcpy(w, prior, sizeof w); }
        else if (sum > best.score) { best.score = sum; best.a = start; best.b = i + 1; }
        if (match >= 0 && SAME(match, i)) match++;
        else { match = -1; for (int j = i - 1; j >= lo + 2 && j > i - 400; j--) if (SAME(j, i) && SAME(j - 1, i - 1) && SAME(j - 2, i - 2)) { match = j + 1; break; } }
    }
    classify(&best, 0, t, s);
    return best;
}

/* how much likelier word v is after its predecessors than by itself */
static double lift(int f, int depth, int z, int y, int v) {
    const double b = W1[f][v]; const u8 *c = cls[f];
    const double g = depth >= 2 ? triple_p(f, z, y, v, b) : pair_p(f, y, v, b);
    const double k = (depth >= 2 ? C3[f][(c[z] * K + c[y]) * K + c[v]] : C2[f][c[y] * K + c[v]]) / CW[f][c[v]];
    return SHARE_W * g / b + (1 - SHARE_W) * k;
}
static double unit_lift(const PNull *z, int f, int y, int v) {    /* the same for words read by a paragraph rule */
    double u = 0, tot = 0, c = 0, cy = 0; u64 k = 1ULL << 40 | (u64)y << 20 | v, j = mix64(k) & z->mask;
    while (z->c[j].k && z->c[j].k != k) j = (j + 1) & z->mask;
    for (int q = 0; q < F; q++) if (q != f) { u += z->uni[q][v]; tot += z->tot[q]; cy += z->uni[q][y]; if (z->c[j].k) c += z->c[j].n[q]; }
    u = (u + 200 * W1[f][v]) / (tot + 200); return (c + 30 * u) / (cy + 30) / u;
}
/* Words. Each word read is weighed against the 80 words around its place in the source (for paragraph rules,
 * the words read from the 80 units around): if the rule picks words no better than their neighbours, the
 * expected ratio at each step is one. The dull explanations are ordinary word pairs at the distances the rule
 * uses, one and two units back and both together, when these are at most MAXGAP words. */
static Hit full_words(const Rule *r, const PNull *pz, const Txt *t, int f, const Stream *s, int lo, int hi) {
    static const double prior[NC] = {.25, .40, .10, .05, .05, .05, .10};
    double w[NC], sum = 0; Hit best = {0, 0, 0, OPEN, 0}; memcpy(w, prior, sizeof w);
    const int unit = 1; int start = lo, depth = 1, match = -1;
    for (int i = lo + 1; i < hi; i++) {
        const int x = s->w[i], y = s->w[i - 1], z = i > lo + 1 ? s->w[i - 2] : 0, before = s->pos[i - 1], d = s->pos[i] - before;
        const i32 *bag; int nb;
        if (r->kind == 2) { int a = i - 40 < 0 ? 0 : i - 40, b = i + 41 > s->n ? s->n : i + 41; bag = s->w + a; nb = b - a; }
        else { int a = s->pos[i] - 40 < 0 ? 0 : s->pos[i] - 40, b = s->pos[i] + 41 > t->m ? t->m : s->pos[i] + 41; bag = t->w + a; nb = b - a; }
        const int e = i > lo + 1 ? s->pos[i] - s->pos[i - 2] : 0, near2 = r->kind != 2 && e && abs(e) <= MAXGAP;
        const int gapped = r->kind == 2 || abs(d) <= MAXGAP, rep = match >= 0 ? s->w[match] : -1;
        /* a refrain read askew leads to a word beside the last one, up to DRIFT places after or before it */
        int near[2][DRIFT + 1], count[2][DRIFT + 1] = {{0}};
        for (int q = 0; q <= DRIFT; q++) for (int g = 0; g < 2; g++) { const int p = g ? before - q : before + q; near[g][q] = p < 0 || p >= t->m || p == s->pos[i] ? -1 : t->w[p]; }
        double mean = 0, meang = 0, here = 0, hereg = 1, mean2 = 0, here2 = 1, meanp = 0, herep = 1; int nr_ = 0;
        for (int j = 0; j < nb; j++) {
            const int v = bag[j]; const double l = lift(f, depth, z, y, v); mean += l; if (v == x) here = l;
            nr_ += v == rep; for (int q = 0; q <= DRIFT; q++) { count[0][q] += v == near[0][q]; count[1][q] += v == near[1][q]; }
            if (gapped) { const double g = r->kind == 2 ? unit_lift(pz, f, y, v) : gap_lift(f, r->rev ? -d : d, y, v); meang += g; if (v == x) hereg = g;
                if (near2) { const double g2 = gap_lift(f, r->rev ? -e : e, z, v); mean2 += g2; meanp += g * g2; if (v == x) { here2 = g2; herep = g * g2; } } }
        }
        mean /= nb; meang /= nb; mean2 /= nb; meanp /= nb;
        const double pT = (1 - FLOOR_W) * here / mean + FLOOR_W;
        double p[NC] = {gapped ? hereg / meang : 1, 1, 1, 1, 1, 1, 1};
        if (near2) { p[2] = here2 / mean2; p[6] = herep / meanp; }
        if (r->kind == 0 && d == 1 && e == 2) p[0] = p[6] = pT;      /* key steps of one: three words running are ordinary prose, not evidence */
        for (int g = 0; g < 2; g++) { double e = 0; for (int q = 0; q <= DRIFT; q++) e += !count[g][q] ? 1 : x == near[g][q] ? (double)nb / count[g][q] : 0; p[3 + g] = .9 * e / (DRIFT + 1) + .1; }
        if (nr_) p[5] = (x == rep ? .9 * nb / nr_ : 0) + .1;
        double m = 0; for (int j = 0; j < NC; j++) m += w[j] * p[j];
        sum += log(pT / m); depth++;
        for (int j = 0; j < NC; j++) w[j] = (1 - SHARE) * w[j] * p[j] / m + SHARE * prior[j];
        if (sum <= 0) { sum = 0; start = i; depth = 1; memcpy(w, prior, sizeof w); }
        else if (sum > best.score) { best.score = sum; best.a = start; best.b = i + 1; }
        if (match >= 0 && SAME(match, i)) match++;
        else { match = -1; for (int j = i - 1; j > lo && j > i - 400; j--) if (SAME(j, i) && SAME(j - 1, i - 1)) { match = j + 1; break; } }
    }
    classify(&best, 1, t, s);
    return best;
}
static Hit full(const Rule *r, const Null *z, const PNull *pz, const Txt *t, int text, const Stream *s, int lo, int hi) {
    const int f = fold[text];
    return r->unit ? full_words(r, pz, t, f, s, lo, hi) : full_letters(r, z, t, f, !author[text], s, lo, hi);
}

/* ---------- results ---------- */
typedef struct { float open, all; } Best;
static Best *bests;                     /* fam * nt */
static long hist[NFAM][400], units[NFAM], streams_[NFAM], gated[NFAM];
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static FILE *out; static int copyno, plants, foldmask = 31;

typedef struct { Stream s; u32 *tmp; Best *best; long hist[NFAM][400], units[NFAM], streams[NFAM], gated[NFAM]; char *buf; size_t len, cap; } Th;

static void say(Th *th, const Rule *r, int text, const Txt *t, const Stream *s, Hit h) {
    if (th->cap - th->len < 40000) { th->cap = 2 * th->cap + 80000; th->buf = realloc(th->buf, th->cap); }
    int n = h.b - h.a, L = r->unit ? t->m : t->n;
    th->len += sprintf(th->buf + th->len, "%d\t%s\t%s\t%s\t%d\t%.2f\t%.2f\t%d\t%s\t", copyno, FAM[r->fam], r->name, r->rev ? "back" : "forward", text, h.score, h.gate, n, CLS[h.cls]);
    /* places in the collection as typed: word numbers, or letter numbers counted through all texts */
    const Copy *C = r->kind == 2 ? r->verse ? &curV : &curP : &cur; const i32 *from = C->from + tstart[text]; const i32 *at = t->at;
    for (int i = h.a; i < h.b && i < h.a + 3000; i++) {
        int p = r->rev && r->kind != 2 ? L - 1 - s->pos[i] : s->pos[i];
        if (!r->unit) { int a = 0, b = t->m; while (b - a > 1) { int m = (a + b) / 2; if (at[m] <= p) a = m; else b = m; } p = letterat[from[a]] + p - at[a]; } else p = from[p];
        th->len += sprintf(th->buf + th->len, "%s%d", i > h.a ? "," : "", p);
    }
    th->len += sprintf(th->buf + th->len, "\n");
}

typedef void (*Sink)(Th *, const Rule *, int, const Txt *, const Stream *, Hit, void *);
static void keep(Th *th, const Rule *r, int text, const Txt *t, const Stream *s, Hit h, void *x) {
    (void)x; Best *b = &th->best[r->fam * nt + text];
    if (h.score > b->all) b->all = h.score;
    if (h.cls == OPEN) { if (h.score > b->open) b->open = h.score; int k = (int)(2 * h.score); th->hist[r->fam][k > 399 ? 399 : k]++; }
    if (h.score >= KEEP) say(th, r, text, t, s, h);
}

/* the fast gate, then the full score around what passes */
static void run(Th *th, const Rule *r, const Null *z, const PNull *pz, int text, int f, const Txt *t, Sink sink, void *arg) {
    Stream *s = &th->s; int n = s->n; th->units[r->fam] += n; th->streams[r->fam]++;
    if (n < 3) return;
    if (r->kind == 2) { Hit h = full(r, z, pz, t, text, s, 0, n); if (h.score > 0) { th->gated[r->fam]++; sink(th, r, text, t, s, h, arg); } return; }
    const double gate = exp(r->unit ? GATE_W : GATE_L), dropby = exp(-10); int start = 0, done = 0; double R = 1, top = 1; int end = 0;
#define EMIT do { if (top >= gate) { int lo = start - 20, hi = end + 60; if (lo < done) lo = done; if (lo < 0) lo = 0; if (hi > n) hi = n; \
        th->gated[r->fam]++; Hit h = full(r, z, pz, t, text, s, lo, hi); h.gate = log(top); if (h.score > 0) { sink(th, r, text, t, s, h, arg); } } } while (0)
    if (!r->unit) {
        const u8 *x = s->x; const float *own = s->own; const float *const *P = (const float *const *)LP[f]; const float *S = z->s[f];
        long idx = x[0], sidx = x[0]; int depth = 1; const long size = z->size;
        for (int i = 1; i < n; i++) {
            int c = x[i]; double o = own[i]; idx = (idx * A + c) % A5; sidx = (sidx * A + c) % size;
            double pt; if (depth >= 4) pt = P[5][idx]; else pt = P[depth + 1][depth == 1 ? idx % A2 : depth == 2 ? idx % A3 : idx % A4];
            double ps = i >= r->order - 1 && (r->kind != 1 || s->ph[i] >= 2) ? S[s->ph[i] * size + sidx] : o;
            R *= ((1 - FLOOR_L) * pt + FLOOR_L * o) / (.5 * ps + .5 * o); depth++;
            if (R > top) { top = R; end = i + 1; if (R > 1e280) { R = 1e100; top = 1e100; } }
            else if (R <= 1 || R < top * dropby) { EMIT; R = top = 1; start = i; depth = 1; }
        }
    } else {
        const i32 *w = s->w;
        for (int i = 1; i < n; i++) {
            const int x = w[i], y = w[i - 1], d = s->pos[i] - s->pos[i - 1];
            double q = (1 - FLOOR_W) * lift(f, 1, 0, y, x) / 1.2 + FLOOR_W;
            if (d <= MAXGAP) q /= .5 + .5 * gap_lift(f, r->rev ? -d : d, y, x);
            R *= q;
            if (R > top) { top = R; end = i + 1; if (R > 1e280) { R = 1e100; top = 1e100; } }
            else if (R <= 1 || R < top * dropby) { EMIT; R = top = 1; start = i; }
        }
    }
    EMIT;
}

/* cycle rules: units of the stream whose first phase falls at position base (may be negative) between lo and hi */
static void take_cycle(Stream *s, const Rule *r, const Txt *t, long base, long lo, long hi) {
    long L = r->unit ? t->m : t->n; if (lo < 0) lo = 0; if (hi > L) hi = L;
    long q = lo > base ? (lo - base) / r->sum : 0, p = base + q * r->sum; room(s, (int)((hi - p) / r->sum + 2) * r->m); int n = 0;
    if (r->m == 1) {
        long k = r->sum; while (p < lo) p += k;
        if (!r->unit) for (; p < hi; p += k) { s->x[n] = t->x[p]; s->own[n] = t->own[p]; s->pos[n] = p; n++; }
        else for (; p < hi; p += k) { s->w[n] = t->w[p]; s->own[n] = t->wown[p]; s->pos[n] = p; n++; }
        memset(s->ph, 0, n);
    } else for (int ph = 0; p < hi; p += r->step[ph], ph = ph + 1 == r->m ? 0 : ph + 1) if (p >= lo) {
        if (!r->unit) { s->x[n] = t->x[p]; s->own[n] = t->own[p]; } else { s->w[n] = t->w[p]; s->own[n] = t->wown[p]; }
        s->pos[n] = p; s->ph[n++] = ph;
    }
    s->n = n;
}
static void take_growing(Stream *s, const Rule *r, const Txt *t, long start) {
    long L = r->unit ? t->m : t->n; room(s, r->m + 1); int n = 0;
    for (int i = 0; i <= r->m; i++) {
        long p = start + r->pre[i]; if (p >= L) break;
        if (!r->unit) { s->x[n] = t->x[p]; s->own[n] = t->own[p]; } else { s->w[n] = t->w[p]; s->own[n] = t->wown[p]; }
        s->pos[n] = p; s->ph[n++] = i < r->phases ? i : r->phases - 1;
    }
    s->n = n;
}
/* paragraph rules: cut[0..k] are word positions within the text */
static void take_units(Stream *s, const Rule *r, const Txt *t, const i32 *cut, int k, int from) {
    room(s, k + 1); int n = 0; const i32 *at = t->at;
    for (int j = from; j < k; j++) {
        int a = cut[j], b = cut[j + 1]; if (!r->unit) { a = at[a]; b = at[b]; }
        int want = r->diag ? j - from + 1 + r->n : r->n; if (b - a < want) continue;
        int p = r->end ? b - want : a + want - 1;
        if (!r->unit) { s->x[n] = t->x[p]; } else s->w[n] = t->w[p];
        s->pos[n] = p; s->ph[n++] = 0;
    }
    s->n = n;
    if (r->rev) for (int i = 0; i < n / 2; i++) {
        int j = n - 1 - i; i32 q = s->pos[i]; s->pos[i] = s->pos[j]; s->pos[j] = q;
        if (r->unit) { q = s->w[i]; s->w[i] = s->w[j]; s->w[j] = q; } else { u8 c = s->x[i]; s->x[i] = s->x[j]; s->x[j] = c; }
    }
}
static int units_of(const Rule *r, int t, i32 *cut) {
    const i32 *c = r->verse ? curV.para : curP.para, *tt = r->verse ? tverse : tpara; int k = r->verse ? nverses(t) : tt[t + 1] - tt[t]; if (k < 1) return 0;
    for (int i = 0; i <= k; i++) cut[i] = c[tt[t] + i] - tstart[t];
    return k;
}
static void null_units(const Rule *r, Null *z, PNull *pz, Th *th) {
    Rule fwd = *r; Stream *s = &th->s; i32 *cut = malloc(4L * (np_ + 2)); fwd.verse = 0;   /* paragraphs supply the null for verses too */
    u32 *cnt[F];
    if (!r->unit) { z->order = 3; z->size = A3; for (int f = 0; f < F; f++) cnt[f] = xcalloc(A3, 4); }
    else { pz->mask = (1 << 20) - 1; pz->c = xcalloc(pz->mask + 1, sizeof(GCell)); for (int f = 0; f < F; f++) { pz->uni[f] = xcalloc(nv, 4); pz->tot[f] = 0; } }
    for (int t = 0; t < nt; t++) {
        int k = units_of(&fwd, t, cut), f = fold[t]; if (!k) continue;
        int last = r->diag ? k : 1;
        for (int from = 0; from < last && from < 40; from++) {
            take_units(s, &fwd, &curP.t[2 * t], cut, k, from);
            for (int i = 0; i < s->n; i++) {
                if (!r->unit) { if (i >= 2) cnt[f][(s->x[i - 2] * A + s->x[i - 1]) * A + s->x[i]]++; }
                else { pz->uni[f][s->w[i]]++; pz->tot[f]++; if (i) { u64 key = 1ULL << 40 | (u64)s->w[i - 1] << 20 | s->w[i], j = mix64(key) & pz->mask; while (pz->c[j].k && pz->c[j].k != key) j = (j + 1) & pz->mask; pz->c[j].k = key; pz->c[j].n[f]++; } }
            }
        }
    }
    if (!r->unit) {
        u32 c[A3]; float a[A], b[A2]; for (int f = 0; f < F; f++) { memset(c, 0, sizeof c); for (int g = 0; g < F; g++) if (g != f) for (int i = 0; i < A3; i++) c[i] += cnt[g][i]; z->s[f] = malloc(4 * A3); float *o[4] = {0, a, b, z->s[f]}; wb(c, 3, o); }
        for (int f = 0; f < F; f++) free(cnt[f]);
    }
    free(cut);
}

/* ---------- plants ---------- */
static u8 *shared7;     /* the seven words from here on stand in a text of another fold too */
static void mark_shared(void) {
    shared7 = xcalloc(nw, 1); u64 mask = (1 << 24) - 1; typedef struct { u64 k; u32 folds; } D; D *d = xcalloc(mask + 1, sizeof(D));
    for (int pass = 0; pass < 2; pass++) for (int t = 0; t < nt; t++) for (int i = tstart[t]; i + 7 <= tstart[t + 1]; i++) {
        u64 k = 1; for (int j = 0; j < 7; j++) k = mix64(k * 131 + oword[i + j] + 1); if (!k) k = 1;
        u64 h = k & mask; while (d[h].k && d[h].k != k) h = (h + 1) & mask;
        if (!pass) { d[h].k = k; d[h].folds |= 1u << fold[t]; } else shared7[i] = (d[h].folds & ~(1u << fold[t])) != 0;
    }
    free(d);
}
static i32 *passages[F][2][2]; static long npass[F][2][2];   /* fold, author, language: start words */
static void list_passages(void) {
    for (int t = 0; t < nt; t++) for (int p = tpara[t]; p < tpara[t + 1]; p++) {
        int lang = persian[p] >= 60 ? 1 : persian[p] <= 10 ? 0 : -1; if (lang < 0 || pstart[p + 1] - pstart[p] < 10) continue;
        i32 **a = &passages[fold[t]][author[t]][lang]; long *n = &npass[fold[t]][author[t]][lang];
        *a = realloc(*a, 4L * (*n + pstart[p + 1] - pstart[p])); for (int w = pstart[p]; w < pstart[p + 1]; w++) (*a)[(*n)++] = w;
    }
}
static int text_of(int w) { int a = 0, b = nt; while (b - a > 1) { int m = (a + b) / 2; if (tstart[m] <= w) a = m; else b = m; } return a; }

typedef struct { double open, any; int cls; long lo, hi; int n; i32 unit[400]; } Found;   /* unit: the best open stretch as read */
static void find(Th *th, const Rule *r, int text, const Txt *t, const Stream *s, Hit h, void *arg) {
    (void)th; (void)text; (void)t; Found *o = arg; long a = s->pos[h.a], b = s->pos[h.b - 1]; if (a > b) { long q = a; a = b; b = q; }
    if (b < o->lo || a > o->hi) return;
    if (h.score > o->any) { o->any = h.score; o->cls = h.cls; }
    if (h.cls == OPEN && h.score > o->open) { o->open = h.score; o->n = 0; for (int i = h.a; i < h.b && o->n < 400; i++) o->unit[o->n++] = r->unit ? s->w[i] : s->x[i]; }
}
static const int LEN[2][12] = {{12, 16, 20, 24, 28, 32, 36, 40, 50, 60, 80, 100}, {4, 6, 8, 10, 12, 15, 18, 22, 26, 30, 40, 60}};

static void plant_rule(Th *th, int ri, const Null *z, const PNull *pz) {
    const Rule *r = &rules[ri]; Rng g = {mix64(ri * 7919ULL + copyno * 104729ULL + 3)}; i32 *cut = malloc(4L * (np_ + nvs + 4));
    const Copy *C = r->kind == 2 ? r->verse ? &curV : &curP : &cur; const int unit = r->unit;
    long u0 = th->units[r->fam], s0 = th->streams[r->fam], g0 = th->gated[r->fam];
    for (int li = 0; li < 12; li++) for (int au = 0; au < 2; au++) for (int lang = 0; lang < 2; lang++) for (int rep = 0; rep < plants; rep++) {
        int n = LEN[unit][li]; if (r->kind == 1 && n > r->m + 1) continue;
        /* a host that can hold it: tried at random, evenly over texts of this author */
        int host = -1, k = 0, from = 0; long base = 0, *at = malloc(sizeof(long) * n); int ph0 = 0;
        for (int tries = 0; tries < 60000 && host < 0; tries++) {
            int t = (int)below(&g, nt); if (author[t] != au) continue; long L = unit ? tstart[t + 1] - tstart[t] : C->t[2 * t].n;
            if (r->kind == 0) {
                ph0 = (int)below(&g, r->m); long span = 0; for (int i = 0; i < n - 1; i++) span += r->step[(ph0 + i) % r->m];
                if (span >= L) continue; long p = below(&g, L - span); for (int i = 0; i < n; i++) { at[i] = p; p += r->step[(ph0 + i) % r->m]; } host = t; base = at[0] - r->pre[ph0];
            } else if (r->kind == 1) { long span = r->pre[n - 1]; if (span >= L) continue; long p = below(&g, L - span); for (int i = 0; i < n; i++) at[i] = p + r->pre[i]; host = t; base = p; }
            else {
                int have = r->verse ? nverses(t) : tpara[t + 1] - tpara[t]; if (have < n) continue;
                k = units_of(r, t, cut); from = r->diag ? (int)below(&g, k) : 0; take_units(&th->s, r, &C->t[2 * t], cut, k, from); if (th->s.n < n) continue;
                int a = (int)below(&g, th->s.n - n + 1); for (int i = 0; i < n; i++) at[i] = th->s.pos[a + i]; host = t;
            }
        }
        if (host < 0) { free(at); continue; }
        int f = fold[host]; if (npass[f][au][lang] < 200) { free(at); continue; }
        /* the passage */
        i32 pw[128]; u8 px[512]; int src = -1, tries = 0;
        for (; tries < 5000; tries++) {
            int w = passages[f][au][lang][below(&g, npass[f][au][lang])], t = text_of(w); if (group[t] == group[host]) continue;
            int m = 0, e = w; if (unit) { e = w + n; } else while (e < tstart[t + 1] && m < n) { m += spellat[oword[e] + 1] - spellat[oword[e]]; e++; }
            if (e > tstart[t + 1] || (!unit && m < n)) continue; int bad = 0;
            for (int j = w - 6 > tstart[t] ? w - 6 : tstart[t]; j < e; j++) bad |= shared7[j]; if (bad) continue;
            m = 0; for (int j = w; j < e; j++) { if (unit) pw[j - w] = oword[j]; else for (int q = spellat[oword[j]]; q < spellat[oword[j] + 1] && m < n; q++) px[m++] = spell[q]; } src = w; break;
        }
        if (src < 0) { free(at); continue; }
        for (int cond = 0; cond < 3; cond++) {      /* 0 exact, 1 one unit in ten wrong, 2 slips in the copy */
            const Txt *H = &C->t[2 * host + (r->kind == 2 ? 0 : r->rev)]; Txt T = *H; long L = unit ? H->m : H->n;
            T.x = malloc(H->n + 1000 + H->n / 100); T.own = malloc(4L * (H->n + 1000 + H->n / 100)); T.w = malloc(4L * (H->m + 1000 + H->m / 20)); T.wown = malloc(4L * (H->m + 1000 + H->m / 20));
            memcpy(T.x, H->x, H->n); memcpy(T.w, H->w, 4L * H->m); memcpy(T.wown, H->wown, 4L * H->m); memcpy(T.own, H->own, 4L * H->n);
            for (int i = 0; i < n; i++) {
                int wrong = cond == 1 && unif(&g) < .1; long q = wrong ? below(&g, L) : 0;
                if (unit) T.w[at[i]] = wrong ? H->w[q] : pw[i]; else T.x[at[i]] = wrong ? H->x[q] : px[i];
            }
            long lo = at[0] < at[n - 1] ? at[0] : at[n - 1], hi = at[0] < at[n - 1] ? at[n - 1] : at[0];
            if (cond == 2 && r->kind != 2) {
                double rate = unit ? 1. / 200 : 1. / 1000; long m = 0; void *old = unit ? (void *)T.w : (void *)T.x; long nlo = lo, nhi = hi;
                i32 *nw_ = NULL; u8 *nx = NULL; if (unit) nw_ = malloc(4L * (L + 1000 + L / 20)); else nx = malloc(L + 1000 + L / 100);
                for (long i = 0; i < L; i++) {
                    if (i == lo) nlo = m; if (i == hi) nhi = m; double u = unif(&g); if (u < rate / 2) continue;
                    if (unit) nw_[m++] = T.w[i]; else nx[m++] = T.x[i];
                    if (u < rate && m < L + 900) { long q = below(&g, L); if (unit) nw_[m++] = H->w[q]; else nx[m++] = H->x[q]; }
                }
                free(old); if (unit) { T.w = nw_; T.m = (int)m; } else { T.x = nx; T.n = (int)m; } L = m; base += nlo - lo; lo = nlo; hi = nhi;
            } else if (cond == 2) { drop(&T); continue; }
            if (unit) own_words(&T, th->tmp); else own_letters(&T);
            Found o = {0, 0, 0, lo, hi, 0, {0}};
            if (r->kind == 2) { take_units(&th->s, r, &T, cut, k, from); run(th, r, z, pz, host, f, &T, find, &o); }
            else for (int off = cond == 2 ? -4 : 0; off <= (cond == 2 ? 4 : 0); off++) {
                if (r->kind == 1) { if (base + off < 0) continue; take_growing(&th->s, r, &T, base + off); }
                else { long b = base + off; b %= r->sum; if (b > 0) b -= r->sum; take_cycle(&th->s, r, &T, b, lo - 100 * r->sum / r->m - 100, hi + 100 * r->sum / r->m + 100); }
                run(th, r, z, pz, host, f, &T, find, &o);
            }
            if (th->cap - th->len < 4000) { th->cap = 2 * th->cap + 80000; th->buf = realloc(th->buf, th->cap); }
            th->len += sprintf(th->buf + th->len, "%s\t%s\t%s\t%d\t%d\t%d\t%d\t%d\t%.2f\t%.2f\t%s\t%d\t%d\n", FAM[r->fam], r->name, r->rev ? "back" : "forward", host, au, lang, n, cond, o.open, o.any, CLS[o.cls], src, unit ? 0 : (int)at[0]);
            th->len--; th->len += sprintf(th->buf + th->len, "\t"); for (int i = 0; i < o.n; i++) th->len += sprintf(th->buf + th->len, i ? ",%d" : "%d", o.unit[i]); th->len += sprintf(th->buf + th->len, "\n");
            drop(&T);
        }
        free(at);
    }
    th->units[r->fam] = u0; th->streams[r->fam] = s0; th->gated[r->fam] = g0; free(cut);
}

/* ---------- workers ---------- */
static int nextrule = 0;
static void *work(void *arg) {
    (void)arg; Th *th = xcalloc(1, sizeof(Th)); th->tmp = xcalloc(nv, 4); th->best = xcalloc((size_t)NFAM * nt, sizeof(Best)); i32 *cut = malloc(4L * (np_ + nvs + 4));
    for (;;) {
        pthread_mutex_lock(&lock); int ri = nr - 1 - nextrule++; pthread_mutex_unlock(&lock); if (ri < 0) break;      /* the longest rules first */
        const Rule *r = &rules[ri]; Null z = {{0}, 0, 0}; PNull pz = {0};
        if (r->kind == 2) null_units(r, &z, &pz, th); else if (!r->unit) null_letters(r, &z);
        if (plants) plant_rule(th, ri, &z, &pz);
        else for (int t = 0; t < nt; t++) if (foldmask >> fold[t] & 1) {
            if (r->kind == 2) {
                int k = units_of(r, t, cut); int last = r->diag ? k : k > 0; const Txt *T = r->verse ? &curV.t[2 * t] : &curP.t[2 * t];
                for (int from = 0; from < last; from++) { take_units(&th->s, r, T, cut, k, from); if (th->s.n < 3) continue; run(th, r, &z, &pz, t, fold[t], T, keep, NULL); }
            } else {
                const Txt *T = &cur.t[2 * t + r->rev]; long L = r->unit ? T->m : T->n;
                if (r->kind == 0) {
                    if (r->m == 1 && L <= 2 * r->sum) continue;
                    for (long b = 1 - r->sum; b <= 0; b++) {
                        if (r->m == 1 && b < 0 && b + 3 * r->sum >= L) continue;
                        take_cycle(&th->s, r, T, b, 0, L); if (th->s.n >= 3) run(th, r, &z, &pz, t, fold[t], T, keep, NULL);
                    }
                }
                else for (long b = 0; b + r->pre[2] < L; b++) { take_growing(&th->s, r, T, b); run(th, r, &z, &pz, t, fold[t], T, keep, NULL); }
            }
        }
        for (int f = 0; f < F; f++) { free(z.s[f]); if (pz.c) free(pz.uni[f]); } free(pz.c);
        if (th->len > 1 << 20 || plants) { pthread_mutex_lock(&lock); fwrite(th->buf, 1, th->len, out); pthread_mutex_unlock(&lock); th->len = 0; }
    }
    pthread_mutex_lock(&lock);
    fwrite(th->buf, 1, th->len, out);
    for (int f = 0; f < NFAM; f++) {
        units[f] += th->units[f]; streams_[f] += th->streams[f]; gated[f] += th->gated[f]; for (int i = 0; i < 400; i++) hist[f][i] += th->hist[f][i];
        for (int t = 0; t < nt; t++) { Best *a = &bests[f * nt + t], *b = &th->best[f * nt + t]; if (b->open > a->open) a->open = b->open; if (b->all > a->all) a->all = b->all; }
    }
    pthread_mutex_unlock(&lock);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "scan WORKDIR OUT [options]\n"); return 1; }
    int control = 0; const char *fams = NULL;
    for (int i = 3; i + 1 < argc; i += 2) {
        if (!strcmp(argv[i], "--copy")) copyno = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "--rules")) control = !strcmp(argv[i + 1], "control");
        else if (!strcmp(argv[i], "--families")) fams = argv[i + 1];
        else if (!strcmp(argv[i], "--folds")) { foldmask = 0; for (const char *p = argv[i + 1]; *p; p++) foldmask |= 1 << (*p - '0'); }
        else if (!strcmp(argv[i], "--plants")) plants = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "--threads")) THREADS = atoi(argv[i + 1]);
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 1; }
    }
    if (plants && !copyno) { fprintf(stderr, "plants go into null copies only\n"); return 1; }
    char corpus[4096]; snprintf(corpus, sizeof corpus, "%s/corpus.bin", argv[1]); load(corpus); make_rules(control, fams);
    char path[4096]; snprintf(path, sizeof path, "%s/classes.bin", argv[1]); FILE *cf = fopen(path, "rb"); if (!cf) { fprintf(stderr, "run classes first\n"); return 1; }
    for (int f = 0; f < F; f++) { cls[f] = xcalloc(nv, 1); if (fread(cls[f], 1, nv, cf) != (size_t)nv) return 2; } fclose(cf);
    pthread_t th[64];
    for (long f = 0; f < F; f++) pthread_create(&th[f], NULL, train, (void *)f);
    for (int f = 0; f < F; f++) pthread_join(th[f], NULL);
    for (long f = 0; f < 2 * F; f++) pthread_create(&th[f], NULL, train_letters, (void *)f);
    for (int f = 0; f < 2 * F; f++) pthread_join(th[f], NULL);
    make_copies(copyno);
    for (long d = 1; d <= MAXGAP; d += 6) { for (long e = d; e < d + 6 && e <= MAXGAP; e++) pthread_create(&th[e], NULL, count_gap, (void *)e); for (long e = d; e < d + 6 && e <= MAXGAP; e++) pthread_join(th[e], NULL); }
    if (plants) { mark_shared(); list_passages(); }
    bests = xcalloc((size_t)NFAM * nt, sizeof(Best)); out = fopen(argv[2], "w"); if (!out) return 1;
    fprintf(stderr, "ready, %d rules\n", nr);
    for (int i = 0; i < THREADS; i++) pthread_create(&th[i], NULL, work, NULL);
    for (int i = 0; i < THREADS; i++) pthread_join(th[i], NULL);
    fclose(out);
    if (!plants) {
        snprintf(path, sizeof path, "%s.best", argv[2]); FILE *f = fopen(path, "w");
        for (int k = 0; k < NFAM; k++) fprintf(f, "#%s\t%ld\t%ld\t%ld\n", FAM[k], units[k], streams_[k], gated[k]);
        for (int k = 0; k < NFAM; k++) for (int t = 0; t < nt; t++) if (bests[k * nt + t].all > 5) fprintf(f, "%s\t%d\t%.2f\t%.2f\n", FAM[k], t, bests[k * nt + t].open, bests[k * nt + t].all);
        fclose(f);
    }
    for (int k = 0; k < NFAM; k++) if (streams_[k]) fprintf(stderr, "%s units %ld streams %ld gated %ld\n", FAM[k], units[k], streams_[k], gated[k]);
    return 0;
}
