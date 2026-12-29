#include "ortak.h"

static i64 is(int n, int t) {
    int m = n*n;
    double *a = ayir(m, sizeof *a), *b = ayir(m, sizeof *b), *c = ayir(m, sizeof *c);
    for (int i = 0; i < m; ++i) {
        GOZ(a,i,m) = (i+t)%7;
        GOZ(b,i,m) = i%5;
        GOZ(c,i,m) = 0;
    }
    for (int i = 0; i < n; ++i)
        for (int k = 0; k < n; ++k) {
            double x = GOZ(a,i*n+k,m);
            for (int j = 0; j < n; ++j)
                GOZ(c,i*n+j,m) = GOZ(c,i*n+j,m) + x * GOZ(b,k*n+j,m);
        }
    double s = 0;
    for (int i = 0; i < m; ++i) s += GOZ(c,i,m);
    free(a); free(b); free(c);
    return (i64)s;
}
