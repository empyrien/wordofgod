/* Small dense linear algebra for model.py. Build: cc -O3 -ffast-math -shared -fPIC -o LIB kernel.c */
#include <math.h>
#include <stdlib.h>
#include <string.h>

/* Cosine-style kernel between two sets of sparse rows with sorted columns. out is na x nb. */
void gram(int na, const long *pa, const int *ca, const float *va,
          int nb, const long *pb, const int *cb, const float *vb, int cols, double *out) {
    float *dense = calloc(cols, sizeof(float));
    for (int i = 0; i < na; i++) {
        for (long k = pa[i]; k < pa[i + 1]; k++) dense[ca[k]] = va[k];
        for (int j = 0; j < nb; j++) {
            double s = 0;
            for (long k = pb[j]; k < pb[j + 1]; k++) s += (double)dense[cb[k]] * vb[k];
            out[(long)i * nb + j] = s;
        }
        for (long k = pa[i]; k < pa[i + 1]; k++) dense[ca[k]] = 0;
    }
    free(dense);
}

static double dot(const double *a, const double *b, int n) {
    double s = 0;
    for (int i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

/* Cholesky factor in the lower triangle, row by row. Returns 0 when it succeeds. */
int chol(int n, double *a) {
    for (int i = 0; i < n; i++) {
        double *ri = a + (long)i * n;
        for (int j = 0; j < i; j++) {
            double *rj = a + (long)j * n;
            ri[j] = (ri[j] - dot(ri, rj, j)) / rj[j];
        }
        double d = ri[i] - dot(ri, ri, i);
        if (d <= 0) return i + 1;
        ri[i] = sqrt(d);
    }
    return 0;
}

/* Solve a x = b for m right-hand sides stored one after another, given chol(a). */
void solve(int n, const double *l, int m, double *b) {
    for (int c = 0; c < m; c++) {
        double *x = b + (long)c * n;
        for (int i = 0; i < n; i++) x[i] = (x[i] - dot(l + (long)i * n, x, i)) / l[(long)i * n + i];
        for (int i = n - 1; i >= 0; i--) {
            x[i] /= l[(long)i * n + i];
            double v = x[i]; const double *r = l + (long)i * n;
            for (int j = 0; j < i; j++) x[j] -= v * r[j];
        }
    }
}

/* a <- inverse of the symmetric positive definite a. */
int invert(int n, double *a) {
    int bad = chol(n, a);
    if (bad) return bad;
    double *b = calloc((long)n * n, sizeof(double));
    for (int i = 0; i < n; i++) b[(long)i * n + i] = 1;
    solve(n, a, n, b);
    memcpy(a, b, (long)n * n * sizeof(double));
    free(b);
    return 0;
}

/* Predict targets from a fit that never saw the rows in s.
   inv is the inverse of the full training matrix, alpha = inv * y (m targets, each of length n),
   k is q x n, the kernel between the q targets and all training rows. out is m x q, var is q
   (the reduction of variance, k' (K_without_s)^-1 k). */
int without(int n, const double *inv, int m, const double *alpha, int ns, const int *s,
            int q, const double *k, double *out, double *var) {
    double *ass = malloc((size_t)(ns ? ns : 1) * (ns ? ns : 1) * sizeof(double));
    double *w = malloc((size_t)(ns ? ns : 1) * sizeof(double)), *kk = malloc((size_t)n * sizeof(double));
    double *z = malloc((size_t)(ns ? ns : 1) * sizeof(double)), *t = malloc((size_t)n * sizeof(double));
    for (int i = 0; i < ns; i++) for (int j = 0; j < ns; j++) ass[(long)i * ns + j] = inv[(long)s[i] * n + s[j]];
    if (ns && chol(ns, ass)) { free(ass); free(w); free(kk); free(z); free(t); return 1; }
    for (int r = 0; r < q; r++) {
        memcpy(kk, k + (long)r * n, n * sizeof(double));
        for (int i = 0; i < ns; i++) kk[s[i]] = 0;
        for (int i = 0; i < ns; i++) z[i] = w[i] = dot(inv + (long)s[i] * n, kk, n);
        if (ns) solve(ns, ass, 1, w);
        for (int c = 0; c < m; c++) {
            const double *al = alpha + (long)c * n; double v = dot(al, kk, n);
            for (int i = 0; i < ns; i++) v -= w[i] * al[s[i]];
            out[(long)c * q + r] = v;
        }
        if (var) {
            double v = 0;
            for (int i = 0; i < n; i++) t[i] = kk[i] != 0 ? dot(inv + (long)i * n, kk, n) : 0;
            v = dot(t, kk, n);
            for (int i = 0; i < ns; i++) v -= w[i] * z[i];
            var[r] = v;
        }
    }
    free(ass); free(w); free(kk); free(z); free(t);
    return 0;
}

/* out (m x n) = y (m x n) times the symmetric inv. Used to refit many shuffled sets of dates at once. */
void refit(int n, const double *inv, int m, const double *y, double *out) {
    for (int c = 0; c < m; c++) for (int i = 0; i < n; i++)
        out[(long)c * n + i] = dot(inv + (long)i * n, y + (long)c * n, n);
}
