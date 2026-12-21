/* Word classes for the word model, one set per fold, learned from the running text of the other folds.
 *
 * classes CORPUS CLASSES.BIN
 *
 * The exchange method: each word sits in one of K classes and moves to the class that best predicts its
 * neighbours. Words seen fewer than five times share a unit with the words that have the same two first and
 * two last letters. */
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef int32_t i32;
#define F 5
#define K 256
#define ROUNDS 8
static i32 h[6], *word, *tstart, *fold, *spellat; static uint8_t *spell; static int nt, nw, nv; static uint8_t *result[F];
static i32 *rd(FILE *f, long n) { i32 *p = calloc(n + 1, 4); if (fread(p, 4, n, f) != (size_t)n) exit(2); return p; }
static int pattern(int v) { const uint8_t *s = spell + spellat[v]; int n = spellat[v + 1] - spellat[v]; int b = n > 1 ? s[1] : 28, c = n > 2 ? s[n - 2] : 28; return ((s[0] * 29 + b) * 29 + c) * 29 + s[n - 1]; }
typedef struct { int a, b; } Pr;
static int cmp(const void *p, const void *q) { const Pr *x = p, *y = q; return x->a != y->a ? (x->a > y->a) - (x->a < y->a) : (x->b > y->b) - (x->b < y->b); }
static inline double xl(double n) { return n > 0 ? n * log(n) : 0; }
static void *learn(void *arg) {
    int f = (int)(long)arg; i32 *cnt = calloc(nv, 4), *unit = calloc(nv, 4); long tokens = 0;
    for (int t = 0; t < nt; t++) if (fold[t] != f) for (int i = tstart[t]; i < tstart[t + 1]; i++) { cnt[word[i]]++; tokens++; }
    int npat = 28 * 29 * 29 * 29, *pat = calloc(npat, 4), U = 0; memset(pat, -1, 4L * npat);
    for (int v = 0; v < nv; v++) if (cnt[v] >= 5) unit[v] = U++; else { int p = pattern(v); if (pat[p] < 0) pat[p] = U++; unit[v] = pat[p]; }
    double *n = calloc(U, 8); for (int v = 0; v < nv; v++) n[unit[v]] += cnt[v];
    Pr *r = malloc(sizeof(Pr) * tokens), *l = malloc(sizeof(Pr) * tokens); long m = 0;
    for (int t = 0; t < nt; t++) if (fold[t] != f) for (int i = tstart[t] + 1; i < tstart[t + 1]; i++) { r[m] = (Pr){unit[word[i - 1]], unit[word[i]]}; l[m++] = (Pr){unit[word[i]], unit[word[i - 1]]}; }
    qsort(r, m, sizeof(Pr), cmp); qsort(l, m, sizeof(Pr), cmp);
    long *ra = calloc(U + 2, 8), *la = calloc(U + 2, 8); for (long i = 0; i < m; i++) { ra[r[i].a + 1]++; la[l[i].a + 1]++; } for (int u = 0; u < U; u++) { ra[u + 1] += ra[u]; la[u + 1] += la[u]; }
    Pr *ord = malloc(sizeof(Pr) * U); for (int u = 0; u < U; u++) ord[u] = (Pr){-(int)n[u], u}; qsort(ord, U, sizeof(Pr), cmp);
    int *cl = malloc(4L * U); for (int i = 0; i < U; i++) cl[ord[i].b] = i % K;
    double *N = calloc(K * K, 8), *R = calloc(K, 8), *C = calloc(K, 8);
    for (long i = 0; i < m; i++) { N[cl[r[i].a] * K + cl[r[i].b]]++; R[cl[r[i].a]]++; C[cl[r[i].b]]++; }
    for (int round = 0; round < ROUNDS; round++) {
        long moved = 0;
        for (int q = 0; q < U; q++) {
            int u = ord[q].b, old = cl[u]; double a[K] = {0}, b[K] = {0}, self = 0, sa = 0, sb = 0;
            for (long i = ra[u]; i < ra[u + 1]; i++) { if (r[i].b == u) self++; else a[cl[r[i].b]]++; } for (long i = la[u]; i < la[u + 1]; i++) if (l[i].b != u) b[cl[l[i].b]]++;
            int ia[K], ib[K], na = 0, nb = 0; for (int c = 0; c < K; c++) { if (a[c]) { ia[na++] = c; sa += a[c]; } if (b[c]) { ib[nb++] = c; sb += b[c]; } }
            if (sa + sb + self == 0) continue;
            for (int i = 0; i < na; i++) N[old * K + ia[i]] -= a[ia[i]]; for (int i = 0; i < nb; i++) N[ib[i] * K + old] -= b[ib[i]];
            N[old * K + old] -= self; R[old] -= sa + self; C[old] -= sb + self;
            double best = -1e300; int to = old;
            for (int c = 0; c < K; c++) {
                double g = 0; for (int i = 0; i < na; i++) if (ia[i] != c) { double x = N[c * K + ia[i]]; g += xl(x + a[ia[i]]) - xl(x); } for (int i = 0; i < nb; i++) if (ib[i] != c) { double x = N[ib[i] * K + c]; g += xl(x + b[ib[i]]) - xl(x); }
                double x = N[c * K + c]; g += xl(x + self + a[c] + b[c]) - xl(x); g -= xl(R[c] + sa + self) - xl(R[c]) + xl(C[c] + sb + self) - xl(C[c]);
                if (g > best) { best = g; to = c; }
            }
            for (int i = 0; i < na; i++) N[to * K + ia[i]] += a[ia[i]]; for (int i = 0; i < nb; i++) N[ib[i] * K + to] += b[ib[i]];
            N[to * K + to] += self; R[to] += sa + self; C[to] += sb + self; cl[u] = to; moved += to != old;
        }
        double L = 0; for (int i = 0; i < K * K; i++) L += xl(N[i]); for (int c = 0; c < K; c++) L -= xl(R[c]) + xl(C[c]);
        fprintf(stderr, "fold %d round %d moved %ld gain per word %.4f\n", f, round, moved, (L + xl(m)) / m);
    }
    result[f] = malloc(nv); for (int v = 0; v < nv; v++) result[f][v] = cl[unit[v]];
    return NULL;
}
int main(int argc, char **argv) {
    if (argc < 3) return 1; FILE *f = fopen(argv[1], "rb"); if (!f || fread(h, 4, 6, f) != 6) return 2;
    nt = h[0]; nw = h[1]; nv = h[2]; word = rd(f, nw); free(rd(f, nw)); tstart = rd(f, nt + 1); free(rd(f, nt + 1)); free(rd(f, h[3] + 1)); free(rd(f, h[3])); free(rd(f, nt + 1)); free(rd(f, h[4] + 1));
    fold = rd(f, nt); free(rd(f, nt)); free(rd(f, nt)); spellat = rd(f, nv + 1); spell = calloc(h[5], 1); if (fread(spell, 1, h[5], f) != (size_t)h[5]) return 2; fclose(f);
    pthread_t th[F]; for (long i = 0; i < F; i++) pthread_create(&th[i], NULL, learn, (void *)i); for (int i = 0; i < F; i++) pthread_join(th[i], NULL);
    FILE *o = fopen(argv[2], "wb"); for (int i = 0; i < F; i++) fwrite(result[i], 1, nv, o); fclose(o); return 0;
}
